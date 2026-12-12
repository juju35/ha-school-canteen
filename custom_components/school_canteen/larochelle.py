"""La Rochelle: the menus of each school kitchen, for its kindergarten and its elementary pupils.

The city publishes its menus in the national `menus collectifs` format (one CSV row per dish, restaurant, eater,
diet and meal) on the La Rochelle agglomeration open data portal, refreshed every week with about three weeks ahead.
Each school kitchen ("1.2 BONGRAINE SCOLAIRE") serves kindergarten and elementary pupils; the standard menu has no
diet (`[]`), the meatless one says `["sans viande"]`.
"""

from __future__ import annotations

import csv
import io
import re
from collections import defaultdict
from datetime import date

import aiohttp

from .api import TIMEOUT, ApiError, Dish, Meal, School
from .const import KIND_ELEMENTARY, KIND_KINDERGARTEN

CSV_URL = (
    "https://opendata.agglo-larochelle.fr/sites/default/files/dataset/792/b913c-e098-4215-b4d5-d987f8b50e85/"
    "menus_collectifs.csv"
)
PORTAL_URL = "https://opendata.agglo-larochelle.fr/visualisation/information/?id=792b913c-e098-4215-b4d5-d987f8b50e85"

EATERS = {"maternelle": KIND_KINDERGARTEN, "élémentaire": KIND_ELEMENTARY}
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
STANDARD = "[]"
MEATLESS = '["sans viande"]'
# menuPlatLabel values -> labels of the integration ("fr" is the French origin of the meat).
ABBREVIATIONS = {"Mat": "Maternelle", "Elem": "Élémentaire"}
LABELS = {"bio": "organic", "label-rouge": "sustainable", "aop": "sustainable", "bbc": "sustainable"}


def school_name(restaurant: str) -> str:
    """ "1.2 BONGRAINE SCOLAIRE" -> "Bongraine"."""
    name = re.sub(r"^\s*\d+(\.\d+)*\s+", "", restaurant)
    name = re.sub(rf"\s+{SCHOOL_MARK}\s*$", "", name, flags=re.IGNORECASE)
    words = " ".join(name.split()).title().split()
    return " ".join(ABBREVIATIONS.get(word, word) for word in words)


def read_rows(text: str) -> list[dict[str, str]]:
    """The CSV rows (comma-separated, first line holds the column names)."""
    return list(csv.DictReader(io.StringIO(text.lstrip("﻿"))))


def parse_schools(rows: list[dict[str, str]]) -> list[School]:
    """Every school kitchen and the pupils it serves: one entry per kitchen and kind."""
    found: dict[tuple[int, str], School] = {}
    for row in rows:
        restaurant = row.get("menuRestaurantNom") or ""
        kind = EATERS.get(row.get("menuRestaurantConvive") or "")
        if SCHOOL_MARK not in restaurant.upper() or kind is None:
            continue
        try:
            restaurant_id = int(row.get("menuRestaurantId") or "")
        except ValueError:
            continue
        found.setdefault((restaurant_id, kind), School(restaurant_id, school_name(restaurant), 0, kind))
    return sorted(found.values(), key=lambda school: (school.name, school.kind != KIND_KINDERGARTEN))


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
        for code in (row.get("menuPlatLabel") or "").split(","):
            label = LABELS.get(code.strip()) or ("french_meat" if code.strip() == "fr" and course == "main" else None)
            if label and label not in labels:
                labels.append(label)
    return labels


def parse_kitchen(rows: list[dict[str, str]], restaurant_id: int, kind: str) -> list[Meal]:
    """Meals of one school kitchen for one kind of pupils, with both snacks, by date."""
    by_day: dict[date, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if (row.get("menuRestaurantId") or "") != str(restaurant_id):
            continue
        try:
            day = date.fromisoformat((row.get("menuDate") or "")[:10])
        except ValueError:
            continue
        by_day[day].append(row)
    meals = []
    for day in sorted(by_day):
        meal = Meal(day=day)
        lunch = [
            row
            for row in by_day[day]
            if row.get("menuRepasType") == LUNCH and EATERS.get(row.get("menuRestaurantConvive") or "") == kind
        ]
        # The standard menu; a kitchen that publishes only diets is read whole.
        standard = [row for row in lunch if (row.get("menuPlatRegime") or STANDARD) == STANDARD] or lunch
        for plat_type, course in COURSES.items():
            course_rows = [row for row in standard if row.get("menuPlatType") == plat_type]
            if names := _names(course_rows):
                meal.dishes[course] = Dish(" / ".join(names), _labels(course_rows, course))
        if "main" not in meal.dishes and "side" in meal.dishes:
            # A meatless day ("Gratin de macaronis aux légumes") has no main course, only a side dish.
            meal.dishes["main"] = meal.dishes.pop("side")
        if main := meal.dishes.get("main"):
            has_main = any(row.get("menuPlatType") == "plat principal" for row in standard)
            plat_type = "plat principal" if has_main else "garniture"
            meatless = _names(
                [row for row in lunch if row.get("menuPlatType") == plat_type and row.get("menuPlatRegime") == MEATLESS]
            )
            if meatless and all(name in meatless for name in main.name.split(" / ")):
                main.labels.append("vegetarian")
        for snack_kind in (KIND_KINDERGARTEN, KIND_ELEMENTARY):
            snack_rows = [
                row
                for row in by_day[day]
                if row.get("menuRepasType") == SNACK
                and EATERS.get(row.get("menuRestaurantConvive") or "") == snack_kind
                and (row.get("menuPlatRegime") or STANDARD) == STANDARD
            ]
            if names := _names(snack_rows):
                meal.dishes[f"snack_{snack_kind}"] = Dish(", ".join(names))
        if meal.dishes:
            meals.append(meal)
    return meals


class LaRochelleCanteenApi:
    """Reads the menus of the school kitchens of La Rochelle."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _rows(self) -> list[dict[str, str]]:
        try:
            async with self._session.get(CSV_URL, timeout=TIMEOUT) as response:
                if response.status != 200:
                    raise ApiError(f"La Rochelle menus: HTTP {response.status}")
                text = await response.text(encoding="utf-8")
        except (aiohttp.ClientError, TimeoutError, UnicodeDecodeError) as err:
            raise ApiError(f"La Rochelle menus: {err}") from err
        rows = read_rows(text)
        if rows and "menuRestaurantId" not in rows[0]:
            raise ApiError("La Rochelle menus: unexpected file")
        return rows

    async def async_schools(self) -> list[School]:
        """Every school kitchen and kind of pupils in the published menus."""
        return parse_schools(await self._rows())

    async def async_meals(self, school: School, since: date) -> list[Meal]:
        """Meals of a school kitchen for its kind of pupils from a day on."""
        return [meal for meal in parse_kitchen(await self._rows(), school.id, school.kind) if meal.day >= since]
