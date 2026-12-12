"""Toulouse: one menu for every kindergarten of the city and one for every elementary school.

Toulouse Métropole publishes the `menus` dataset (one row per dish: date, course order, dish, population) on its
Opendatasoft portal. When the portal cannot be reached (it is often filtered out by DNS blockers), the copy data.gouv.fr
serves with its tabular API is read instead; its columns carry the same names, capitalised.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from datetime import date
from typing import Any

import aiohttp

from .api import TIMEOUT, ApiError, Dish, Meal, School
from .const import KIND_ELEMENTARY, KIND_KINDERGARTEN

RECORDS_URL = "https://data.toulouse-metropole.fr/api/explore/v2.1/catalog/datasets/menus/records"
TABULAR_URL = "https://tabular-api.data.gouv.fr/api/resources/41885e64-c5b0-4fbe-83a3-d27f39dde1ad/data/"
PORTAL_URL = "https://data.toulouse-metropole.fr/explore/dataset/menus/"
PAGE = 100
MAX_PAGES = 50

_LOGGER = logging.getLogger(__name__)

POPULATIONS = {KIND_KINDERGARTEN: ".Maternelle", KIND_ELEMENTARY: ".Primaire"}
# Ordre_Plat -> course; 6 is the bread, left out, and 7 the afternoon snack.
COURSES = {1: "starter", 2: "main", 3: "side", 4: "dairy", 5: "dessert"}
SNACK = 7
LUNCH = "REPAS MIDI"
# Dish codes of meatless dishes ("pépites végétales", "boulettes seitan lentilles"…).
MEATLESS_PREFIX = "PSV"


def school(kind: str, name: str) -> School:
    """The city-wide menu followed, as a school (no id, no sector)."""
    return School(0, name, 0, kind)


def tidy(text: Any) -> str | None:
    """Single spaces, and sentence case for the upper-case labels ("ROULE AU FROMAGE" -> "Roule au fromage")."""
    if text is None:
        return None
    words = " ".join(str(text).split())
    if not words:
        return None
    letters = [c for c in words if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) > len(letters) / 2:
        words = words.lower()
    return words[0].upper() + words[1:]


def _day(row: dict[str, Any]) -> date | None:
    try:
        return date.fromisoformat(str(row["datemenu"])[:10])
    except (KeyError, ValueError):
        return None


def _dish(rows: list[dict[str, Any]]) -> Dish | None:
    """The dishes of one course, alternatives joined ("Rillettes de la mer / Pâté gascon")."""
    names: list[str] = []
    for row in rows:
        name = tidy(row.get("libelle_plat"))
        if name and name not in names:
            names.append(name)
    return Dish(" / ".join(names)) if names else None


def parse_rows(rows: list[dict[str, Any]], kind: str) -> list[Meal]:
    """Meals of one population (kindergarten or elementary), with both snacks, by date."""
    population = POPULATIONS[kind]
    by_day: dict[date, list[dict[str, Any]]] = defaultdict(list)
    for raw in rows:
        # The portal names its columns in lower case, the data.gouv.fr copy capitalised.
        row = {str(key).lower(): value for key, value in raw.items()}
        if (day := _day(row)) is not None:
            by_day[day].append(row)
    meals = []
    for day in sorted(by_day):
        meal = Meal(day=day)
        for order, course in COURSES.items():
            course_rows = [
                row
                for row in by_day[day]
                if row.get("ordre_plat") == order
                and row.get("libelle_population_cible") == population
                and row.get("libelle_repas") == LUNCH
            ]
            if dish := _dish(course_rows):
                codes = [str(row.get("code_plat", "")) for row in course_rows]
                if course == "main" and all(code.startswith(MEATLESS_PREFIX) for code in codes):
                    dish.labels.append("vegetarian")
                meal.dishes[course] = dish
        for snack_kind, snack_population in POPULATIONS.items():
            snack_rows = [
                row
                for row in by_day[day]
                if row.get("ordre_plat") == SNACK and row.get("libelle_population_cible") == snack_population
            ]
            if dish := _dish(snack_rows):
                meal.dishes[f"snack_{snack_kind}"] = dish
        if meal.dishes:
            meals.append(meal)
    return meals


class ToulouseCanteenApi:
    """Reads the city-wide menus of Toulouse."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, url: str, params: dict[str, Any] | None) -> Any:
        try:
            async with self._session.get(url, params=params, timeout=TIMEOUT) as response:
                if response.status != 200:
                    raise ApiError(f"Toulouse menus: HTTP {response.status}")
                return await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ApiError(f"Toulouse menus: {err}") from err

    async def _portal_rows(self, since: date) -> list[dict[str, Any]]:
        """Rows of the city's portal from a day on, page after page."""
        rows: list[dict[str, Any]] = []
        for page in range(MAX_PAGES):
            payload = await self._get(
                RECORDS_URL,
                {"where": f"datemenu>=date'{since.isoformat()}'", "limit": PAGE, "offset": page * PAGE},
            )
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise ApiError("Toulouse menus: unexpected answer")
            rows.extend(row for row in payload["results"] if isinstance(row, dict))
            if len(payload["results"]) < PAGE:
                break
        return rows

    async def _tabular_rows(self) -> list[dict[str, Any]]:
        """Every row of the data.gouv.fr copy, following its next links."""
        rows: list[dict[str, Any]] = []
        url: str | None = TABULAR_URL
        params: dict[str, Any] | None = {"page_size": PAGE}
        for _ in range(MAX_PAGES):
            if url is None:
                break
            payload = await self._get(url, params)
            if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
                raise ApiError("Toulouse menus: unexpected answer")
            rows.extend(row for row in payload["data"] if isinstance(row, dict))
            url, params = (payload.get("links") or {}).get("next"), None
        return rows

    async def async_meals(self, kind: str, since: date) -> list[Meal]:
        """Meals of a population from a day on."""
        try:
            rows = await self._portal_rows(since)
        except ApiError as err:
            _LOGGER.debug("Toulouse portal unreachable (%s), reading the data.gouv.fr copy", err)
            rows = await self._tabular_rows()
        return [meal for meal in parse_rows(rows, kind) if meal.day >= since]
