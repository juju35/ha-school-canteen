"""Towns publishing the national `menus collectifs` format, La Rochelle first.

The format (SCDL, schema.data.gouv.fr/scdl/menus-collectifs) has one CSV row per dish, restaurant, eater, diet and
meal. A school kitchen ("1.2 BONGRAINE SCOLAIRE") serves kindergarten or elementary pupils (`menuRestaurantConvive`);
the standard menu has no diet (`[]`), the meatless one says `["sans viande"]`.

La Rochelle publishes it every week on its agglomeration's open data portal, about three weeks ahead; any other town
is followed from the address of its file.
"""

from __future__ import annotations

import csv
import html
import io
import json
import logging
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date

import aiohttp

from .api import TIMEOUT, ApiError, Dish, Meal
from .const import KIND_ELEMENTARY, KIND_KINDERGARTEN

CSV_URL = (
    "https://opendata.agglo-larochelle.fr/sites/default/files/dataset/792/b913c-e098-4215-b4d5-d987f8b50e85/"
    "menus_collectifs.csv"
)
# The dataset page (its id is stable) lists every published version of the file and its address.
PORTAL_URL = "https://opendata.agglo-larochelle.fr/visualisation/information/?id=792b913c-e098-4215-b4d5-d987f8b50e85"
FILE_NAME = "menus_collectifs.csv"
GONE = (404, 410)

_LOGGER = logging.getLogger(__name__)

EATERS = {
    "maternelle": KIND_KINDERGARTEN,
    "élémentaire": KIND_ELEMENTARY,
    "elementaire": KIND_ELEMENTARY,
    "primaire": KIND_ELEMENTARY,
}
SCHOOL_MARK = "SCOLAIRE"
LUNCH = "déjeuner"
SNACK = "goûter"
# menuPlatType -> course; bread ("pain") and extras ("autre": a chocolate on the last day…) are left out of lunch.
COURSES = {
    "entrée": "starter",
    "plat principal": "main",
    "garniture": "side",
    "produit laitier": "dairy",
    "dessert": "dessert",
}
MEATLESS_WORDS = ("sans viande", "végétarien", "vegetarien")
# menuPlatLabel values -> labels of the integration ("fr" is the French origin of the meat).
ABBREVIATIONS = {"Mat": "Maternelle", "Elem": "Élémentaire"}
LABELS = {"bio": "organic", "label-rouge": "sustainable", "aop": "sustainable", "bbc": "sustainable"}


def school_name(restaurant: str) -> str:
    """ "1.2 BONGRAINE SCOLAIRE" -> "Bongraine"."""
    name = re.sub(r"^\s*\d+(\.\d+)*\s+", "", restaurant)
    name = re.sub(rf"\s+{SCHOOL_MARK}\s*$", "", name, flags=re.IGNORECASE)
    words = " ".join(name.split()).title().split()
    return " ".join(ABBREVIATIONS.get(word, word) for word in words)


def find_csv_url(page: str) -> str | None:
    """Address of the latest version of the menus file, read from the dataset page.

    The page carries its dataset description as JSON in the `ctx-dataset-schema` attribute (HTML-escaped, braces
    preceded by a backslash); `resources_versions` lists each file and its versions with their addresses.
    """
    if match := re.search(r'ctx-dataset-schema="([^"]*)"', page):
        try:
            schema = json.loads(html.unescape(match.group(1)).replace("\\{", "{").replace("\\}", "}"))
        except ValueError:
            schema = {}
        for resource in schema.get("resources_versions") or []:
            if str(resource.get("name", "")).lower() != FILE_NAME:
                continue
            versions = sorted(resource.get("versions") or [], key=lambda version: str(version.get("creation_date")))
            for version in reversed(versions):
                if str(url := version.get("filepath", "")).startswith("https://"):
                    return url
    # Any link to the file in the page, the last one being the newest.
    links = re.findall(r"https://[^\s\"'<>&]+/" + re.escape(FILE_NAME), html.unescape(page).replace("\\/", "/"))
    return links[-1] if links else None


@dataclass(frozen=True)
class Kitchen:
    """A school kitchen and the kind of pupils followed there."""

    key: str  # menuRestaurantId, else menuRestaurantNom
    name: str
    kind: str
    publisher: str  # menuCollNom: the town or the body publishing the menus
    publisher_id: str  # menuCollSiret


def read_rows(text: str) -> list[dict[str, str]]:
    """The CSV rows; the format allows commas or semicolons."""
    text = text.lstrip("\ufeff")
    header = text.split("\n", 1)[0]
    delimiter = ";" if header.count(";") > header.count(",") else ","
    return [
        {key.strip(): (value or "").strip() for key, value in row.items() if key}
        for row in csv.DictReader(io.StringIO(text), delimiter=delimiter)
    ]


def _key(row: dict[str, str]) -> str:
    return row.get("menuRestaurantId") or row.get("menuRestaurantNom") or ""


def _kind(row: dict[str, str]) -> str | None:
    """Kind of pupils of a row: its eaters, else (eaters not given) the restaurant type."""
    eaters = (row.get("menuRestaurantConvive") or "").lower()
    if eaters:
        return EATERS.get(eaters)
    return EATERS.get((row.get("menuRestaurantType") or "").lower())


def _is_school(row: dict[str, str]) -> bool:
    restaurant_type = (row.get("menuRestaurantType") or "").lower()
    return restaurant_type in EATERS or SCHOOL_MARK in (row.get("menuRestaurantNom") or "").upper()


def _diet(row: dict[str, str]) -> str:
    """The diet of a row, "" for the standard menu (`[]`, empty)."""
    return re.sub(r'[\[\]"]', "", row.get("menuPlatRegime") or "").strip().lower()


def _meatless(row: dict[str, str]) -> bool:
    return any(word in _diet(row) for word in MEATLESS_WORDS)


def parse_kitchens(rows: list[dict[str, str]]) -> list[Kitchen]:
    """Every school kitchen and kind of pupils in the file: one entry per kitchen and kind."""
    found: dict[tuple[str, str], Kitchen] = {}
    for row in rows:
        if not _is_school(row) or (kind := _kind(row)) is None or not (key := _key(row)):
            continue
        found.setdefault(
            (key, kind),
            Kitchen(
                key,
                school_name(row.get("menuRestaurantNom") or key),
                kind,
                row.get("menuCollNom") or row.get("menuEtablissementNom") or "",
                row.get("menuCollSiret") or "",
            ),
        )
    return sorted(found.values(), key=lambda kitchen: (kitchen.name, kitchen.kind != KIND_KINDERGARTEN))


def _names(rows: list[dict[str, str]]) -> list[str]:
    names: list[str] = []
    for row in rows:
        name = " ".join((row.get("menuPlatNom") or "").split())
        if name and name not in names:
            names.append(name)
    return names


def _labels(rows: list[dict[str, str]], course: str) -> list[str]:
    labels: list[str] = []
    for row in rows:
        for raw in re.split(r"[,;|]", row.get("menuPlatLabel") or ""):
            code = raw.strip().lower()
            label = LABELS.get(code) or ("french_meat" if code == "fr" and course == "main" else None)
            if label and label not in labels:
                labels.append(label)
    return labels


def parse_kitchen(rows: list[dict[str, str]], key: str, kind: str) -> list[Meal]:
    """Meals of one school kitchen for one kind of pupils, with both snacks, by date."""
    by_day: dict[date, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if _key(row) != key:
            continue
        try:
            day = date.fromisoformat((row.get("menuDate") or "")[:10])
        except ValueError:
            continue
        by_day[day].append(row)
    meals = []
    for day in sorted(by_day):
        meal = Meal(day=day)
        lunch = [row for row in by_day[day] if (row.get("menuRepasType") or "").lower() == LUNCH and _kind(row) == kind]
        # The standard menu; a kitchen that publishes only diets is read whole.
        standard = [row for row in lunch if not _diet(row)] or lunch
        for plat_type, course in COURSES.items():
            course_rows = [row for row in standard if (row.get("menuPlatType") or "").lower() == plat_type]
            if names := _names(course_rows):
                meal.dishes[course] = Dish(" / ".join(names), _labels(course_rows, course))
        if "main" not in meal.dishes and "side" in meal.dishes:
            # A meatless day ("Gratin de macaronis aux légumes") has no main course, only a side dish.
            meal.dishes["main"] = meal.dishes.pop("side")
        if main := meal.dishes.get("main"):
            has_main = any((row.get("menuPlatType") or "").lower() == "plat principal" for row in standard)
            plat_type = "plat principal" if has_main else "garniture"
            meatless = _names(
                [row for row in lunch if (row.get("menuPlatType") or "").lower() == plat_type and _meatless(row)]
            )
            if meatless and all(name in meatless for name in main.name.split(" / ")):
                main.labels.append("vegetarian")
        for snack_kind in (KIND_KINDERGARTEN, KIND_ELEMENTARY):
            snack_rows = [
                row
                for row in by_day[day]
                if (row.get("menuRepasType") or "").lower() == SNACK and _kind(row) == snack_kind and not _diet(row)
            ]
            if names := _names(snack_rows):
                meal.dishes[f"snack_{snack_kind}"] = Dish(", ".join(names))
        if meal.dishes:
            meals.append(meal)
    return meals


class ScdlCanteenApi:
    """Reads a `menus collectifs` file; for La Rochelle, finds the file again on its dataset page if it moves."""

    def __init__(self, session: aiohttp.ClientSession, csv_url: str, dataset_page: str | None = None) -> None:
        self._session = session
        self.csv_url = csv_url
        self._dataset_page = dataset_page

    async def _get(self, url: str) -> tuple[int, str]:
        try:
            async with self._session.get(url, timeout=TIMEOUT) as response:
                if response.status != 200:
                    return response.status, ""
                return response.status, await response.text(encoding="utf-8")
        except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError, ValueError) as err:
            raise ApiError(f"Menus file: {err}") from err

    async def _rows(self) -> list[dict[str, str]]:
        status, text = await self._get(self.csv_url)
        if status in GONE and self._dataset_page:
            page_status, page = await self._get(self._dataset_page)
            url = find_csv_url(page) if page_status == 200 else None
            if url and url != self.csv_url:
                _LOGGER.info("Menus file moved to %s", url)
                self.csv_url = url
                status, text = await self._get(url)
        if status != 200:
            raise ApiError(f"Menus file: HTTP {status}")
        rows = read_rows(text)
        if not rows or "menuPlatNom" not in rows[0] or "menuDate" not in rows[0]:
            raise ApiError("Menus file: not in the menus collectifs format")
        return rows

    async def async_kitchens(self) -> list[Kitchen]:
        """Every school kitchen and kind of pupils in the published menus."""
        return parse_kitchens(await self._rows())

    async def async_meals(self, key: str, kind: str, since: date) -> list[Meal]:
        """Meals of a school kitchen for a kind of pupils from a day on."""
        return [meal for meal in parse_kitchen(await self._rows(), key, kind) if meal.day >= since]
