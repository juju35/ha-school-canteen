"""Client of the Rennes Métropole open data portal: schools and canteen menus.

Two datasets of data.rennesmetropole.fr:

- ``ecoles-rennes``: every public kindergarten and elementary school of Rennes, with its supply
  sector (``secteur``);
- ``menus-cantines``: one record per day and sector, with every course and its label codes.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from typing import Any

import aiohttp

from .const import API_BASE, DATASET_MENUS, DATASET_SCHOOLS, KIND_ELEMENTARY, KIND_KINDERGARTEN

TIMEOUT = aiohttp.ClientTimeout(total=30)
# The Explore API serves at most 100 records per page.
PAGE = 100

# Course -> (text field, code field) in the menus dataset. "gouter" is the kindergarten snack and
# "gouter_02" the elementary one, as the city's menu pages show them.
FIELDS: dict[str, tuple[str, str]] = {
    "starter": ("entree", "code_entree"),
    "main": ("plat", "code_plat"),
    "side": ("legumes", "code_legumes"),
    "dairy": ("laitage", "code_laitage"),
    "dessert": ("dessert", "code_dessert"),
    "snack_kindergarten": ("gouter", "code_gouter"),
    "snack_elementary": ("gouter_02", "code_gouter_02"),
}
LUNCH = ("starter", "main", "side", "dairy", "dessert")

# Label codes of the dataset -> stable label keys. AB and VBF are the codes used before June 2021.
LABELS: dict[str, str] = {
    "BIO": "organic",
    "AB": "organic",
    "LOC": "local",
    "FR": "french_meat",
    "VBF": "french_meat",
    "VPF": "french_meat",
    "DUR": "sustainable",
    "VEGE": "vegetarian",
    "SVP": "vegetarian",
    "PLC": "vegetarian",
    "FLS": "seasonal",
    "UEL": "eu_dairy",
    "UEF": "eu_fruit_vegetable",
}
_CODE_SPLIT = re.compile(r"[\s/,;+]+")
# Words the portal puts in every course of a day without lunch, and how to show them.
CLOSED_WORDS: dict[str, str] = {
    "JOUR FERIE": "Férié",
    "PONT": "Pont",
    "PONT DE L’ASCENSION": "Pont de l’Ascension",
    "VACANCES SCOLAIRES": "Vacances",
    "FERIE": "Férié",
    "VACANCES": "Vacances",
    "FERME": "Fermé",
    "GREVE": "Grève",
    "PAS DE REPAS": "Pas de repas",
    "PAS DE CANTINE": "Pas de cantine",
}


class ApiError(Exception):
    """The portal could not be reached or answered something unexpected."""


@dataclass(frozen=True)
class School:
    """A school of the city, and the supply sector whose menus it serves."""

    id: int
    name: str
    sector: int
    kind: str  # kindergarten | elementary


@dataclass
class Dish:
    """One course: its text and the labels of its codes."""

    name: str
    labels: list[str] = field(default_factory=list)


@dataclass
class Meal:
    """The lunch and the afternoon snacks of one day in one sector."""

    day: date
    dishes: dict[str, Dish] = field(default_factory=dict)
    day_comment: str | None = None
    week_comment: str | None = None
    closed: str | None = None  # "Férié"… when school lunch is cancelled

    @property
    def served(self) -> bool:
        """A lunch is served that day (some course is filled in)."""
        return self.closed is None and any(course in self.dishes for course in LUNCH)

    @property
    def closed_reason(self) -> str | None:
        """Why no lunch is served (public holiday, holiday, strike…): the courses' word, else the comments."""
        if self.served:
            return None
        return self.closed or self.day_comment or self.week_comment or None

    def labels(self) -> list[str]:
        """Every label of the lunch, once, in serving order."""
        seen: list[str] = []
        for course in LUNCH:
            dish = self.dishes.get(course)
            if dish:
                seen.extend(label for label in dish.labels if label not in seen)
        return seen


def _text(value: Any) -> str | None:
    """A trimmed string with single spaces, or None when empty."""
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def sort_key(text: str) -> str:
    """Accent-insensitive sort key ("École" with "Ecole")."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).casefold()


def _plain(text: str) -> str:
    """Upper case without accents, to compare portal words."""
    return sort_key(text).upper().replace("'", "’")


def parse_labels(codes: Any) -> list[str]:
    """Label keys of a code field such as ``"UEL/ BIO"`` (unknown codes kept in lower case).

    The field sometimes holds a sentence ("Repas de fin d'année") or a closing word ("FERIE") instead of codes:
    neither gives labels.
    """
    text = _text(codes)
    if not text or any(c.islower() for c in text) or _plain(text) in CLOSED_WORDS:
        return []
    labels: list[str] = []
    for code in _CODE_SPLIT.split(text.upper()):
        if not code:
            continue
        label = LABELS.get(code, code.lower())
        if label not in labels:
            labels.append(label)
    return labels


def school_kind(specialty: Any, name: str) -> str:
    """Kindergarten or elementary, from the school's main specialty, else its name."""
    text = f"{specialty or ''} {name}".lower()
    return KIND_KINDERGARTEN if "maternelle" in text else KIND_ELEMENTARY


def parse_school(record: dict[str, Any]) -> School | None:
    """A school record of ``ecoles-rennes``, or None when it lacks an id, a name or a sector."""
    name = _text(record.get("organom"))
    try:
        school_id = int(record["id_sitorg"])
        sector = int(record["secteur"])
    except (KeyError, TypeError, ValueError):
        return None
    if not name:
        return None
    return School(school_id, name, sector, school_kind(record.get("nom_specialite_principale"), name))


def _closure(notice: str | None) -> str | None:
    """Only recognize closure headings, never a mention inside a menu description."""
    text = _plain(notice or "")
    if text in CLOSED_WORDS:
        return CLOSED_WORDS[text]
    if re.match(r"^VACANCES(?: SCOLAIRES)? (?:DE |D’|DU |DES )", text):
        return "Vacances"
    if re.match(r"^PONT (?:DE L’|D’)?ASCENSION\b", text):
        return "Pont de l’Ascension"
    if re.match(r"^(?:JOUR )?FERIE(?: *[(:-]|$)", text):
        return "Férié"
    return None


def parse_meal(record: dict[str, Any]) -> Meal | None:
    """A menu record of ``menus-cantines``, or None when its date is missing or malformed."""
    try:
        day = date.fromisoformat(str(record["date"])[:10])
    except (KeyError, ValueError):
        return None
    meal = Meal(day=day, day_comment=_text(record.get("ouverture")), week_comment=_text(record.get("type")))
    for course, (text_field, code_field) in FIELDS.items():
        name = _text(record.get(text_field))
        if name:
            meal.dishes[course] = Dish(name, parse_labels(record.get(code_field)))
    texts = {_plain(dish.name) for course, dish in meal.dishes.items() if course in LUNCH}
    if texts and texts <= CLOSED_WORDS.keys():
        # "FERIE" in every course: a day without lunch, whatever the comments say.
        meal.closed = CLOSED_WORDS[min(texts)]
        meal.dishes.clear()
    elif reason := _closure(meal.day_comment):
        # A daily closure notice takes precedence over populated courses.
        meal.closed = reason
        meal.dishes.clear()
    elif len(texts) == 1 and sum(course in meal.dishes for course in LUNCH) > 1:
        # One text in every course ("Repas de fin d'année"): shown once, as the main course.
        only = next(dish for course, dish in meal.dishes.items() if course in LUNCH)
        meal.dishes = {
            course: dish
            for course, dish in meal.dishes.items()
            if course not in LUNCH and _plain(dish.name) != _plain(only.name)
        }
        meal.dishes["main"] = only
    return meal


class RennesCanteenApi:
    """Reads the schools and the menus of the Rennes open data portal."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, path: str, params: dict[str, Any]) -> Any:
        url = f"{API_BASE}/{path}"
        try:
            async with self._session.get(url, params=params, timeout=TIMEOUT) as response:
                if response.status != 200:
                    raise ApiError(f"{path}: HTTP {response.status}")
                return await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ApiError(f"{path}: {err}") from err

    async def _records(self, dataset: str, params: dict[str, Any]) -> list[dict[str, Any]]:
        """Every record of a query, page after page."""
        records: list[dict[str, Any]] = []
        offset = 0
        while True:
            payload = await self._get(f"{dataset}/records", {**params, "limit": PAGE, "offset": offset})
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise ApiError(f"{dataset}: unexpected answer")
            page = [record for record in payload["results"] if isinstance(record, dict)]
            records.extend(page)
            offset += PAGE
            total = payload.get("total_count")
            if len(page) < PAGE or not isinstance(total, int) or offset >= total:
                return records

    async def async_schools(self) -> list[School]:
        """Every school with a sector, sorted by name, one per id."""
        records = await self._records(
            DATASET_SCHOOLS,
            {"select": "id_sitorg,organom,secteur,nom_specialite_principale", "order_by": "organom"},
        )
        schools: dict[int, School] = {}
        for record in records:
            school = parse_school(record)
            if school is not None:
                schools.setdefault(school.id, school)
        return sorted(schools.values(), key=lambda school: sort_key(school.name))

    async def async_school(self, school_id: int) -> School | None:
        """One school, by its id (its sector can change from one school year to the next)."""
        records = await self._records(DATASET_SCHOOLS, {"where": f"id_sitorg={int(school_id)}"})
        return next((s for s in map(parse_school, records) if s is not None), None)

    async def async_meals(self, sector: int, since: date) -> list[Meal]:
        """Meals of a sector from a day on, by date."""
        records = await self._records(
            DATASET_MENUS,
            {"where": f"secteur={int(sector)} and date>=date'{since.isoformat()}'", "order_by": "date"},
        )
        meals: dict[date, Meal] = {}
        for record in records:
            meal = parse_meal(record)
            if meal is not None:
                meals[meal.day] = meal
        return [meals[day] for day in sorted(meals)]
