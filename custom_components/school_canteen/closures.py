"""School closures from dedicated HA calendars, then French open data."""

from __future__ import annotations

import asyncio
import logging
import re
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .api import Meal
from .const import CITY_LA_ROCHELLE, CITY_RENNES, CITY_TOULOUSE

_LOGGER = logging.getLogger(__name__)
ACADEMIES = {CITY_RENNES: "Rennes", CITY_TOULOUSE: "Toulouse", CITY_LA_ROCHELLE: "Poitiers"}
SCHOOLS = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-calendrier-scolaire/records"
HOLIDAYS = "https://calendrier.api.gouv.fr/jours-feries"
PARIS = ZoneInfo("Europe/Paris")


def _day(value: str) -> date:
    instant = datetime.fromisoformat(value)
    return instant.astimezone(PARIS).date() if instant.tzinfo else instant.date()


def school_days(rows: list[dict[str, Any]]) -> dict[date, str]:
    """The ministry's end date is the day classes resume, or the day itself for a one-day bridge."""
    days = {}
    for row in rows:
        title = row.get("description", "")
        if row.get("population") == "Enseignants" or not re.match(r"^(vacances|pont)\b", title, re.IGNORECASE):
            continue
        first, last = _day(row["start_date"]), _day(row["end_date"])
        for offset in range(min(120, max(1, (last - first).days))):
            days[first + timedelta(days=offset)] = title
    return days


class Closures:
    """One cache per school. Calendar changes are checked on each menu refresh."""

    def __init__(self, hass: HomeAssistant, city: str) -> None:
        self.hass = hass
        self.city = city
        self.cache: dict[str, tuple[datetime, dict[date, str]]] = {}

    def _setting(self, name: str, default: str) -> str:
        helper = self.hass.states.get(f"input_text.{name}")
        return helper.state.strip() if helper and helper.state not in ("unknown", "unavailable", "") else default

    async def _calendar(self, entity: str, first: date, last: date, school: bool) -> dict[date, str] | None:
        if not re.fullmatch(r"calendar\.[a-z0-9_]+", entity):
            return None
        state = self.hass.states.get(entity)
        if state is None or state.state not in ("on", "off"):
            return None
        try:
            async with asyncio.timeout(5):
                reply = await self.hass.services.async_call(
                    "calendar",
                    "get_events",
                    {
                        "entity_id": entity,
                        "start_date_time": dt_util.start_of_local_day(first),
                        "end_date_time": dt_util.start_of_local_day(last + timedelta(days=1)),
                    },
                    blocking=True,
                    return_response=True,
                )
            days = {}
            for event in reply[entity]["events"]:
                start, end = max(first, _day(event["start"])), min(last + timedelta(days=1), _day(event["end"]))
                for offset in range((end - start).days):
                    days[start + timedelta(days=offset)] = (event.get("summary") or "Vacances") if school else "Férié"
            return days
        except (HomeAssistantError, TimeoutError, ValueError, TypeError, KeyError, AttributeError, aiohttp.ClientError):
            _LOGGER.debug("Could not read %s", entity, exc_info=True)
            return None

    async def _official(self, year: int, school: bool) -> dict[date, str]:
        params = {}
        if school:
            academy = self._setting("school_academy", ACADEMIES.get(self.city, ""))
            if not re.fullmatch(r"[a-zA-ZÀ-ÿ -]+", academy):
                return {}
            url = SCHOOLS
            params = {"where": f"location='{academy}' AND annee_scolaire='{year}-{year + 1}'", "limit": "100"}
        else:
            zone = self._setting("holiday_zone", "metropole")
            if not re.fullmatch("[a-z-]+", zone):
                return {}
            url = f"{HOLIDAYS}/{zone}/{year}.json"
        key = f"{url}{params}"
        now = dt_util.utcnow()
        self.cache = {k: v for k, v in self.cache.items() if v[0] > now}
        if key in self.cache:
            return self.cache[key][1]
        try:
            async with asyncio.timeout(5), async_get_clientsession(self.hass).get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
            days = school_days(data["results"]) if school else {date.fromisoformat(day): "Férié" for day in data}
        except (aiohttp.ClientError, TimeoutError, ValueError, TypeError, KeyError, AttributeError):
            _LOGGER.debug("Government calendar unavailable", exc_info=True)
            return {}
        self.cache[key] = (now + timedelta(days=1), days)
        return days

    async def _source(self, school: bool, first: date, last: date) -> dict[date, str]:
        entity = (
            self._setting("school_calendar", "calendar.vacances_scolaires")
            if school
            else self._setting("holiday_calendar", "calendar.france")
        )
        days = await self._calendar(entity, first, last, school)
        if days is not None:
            return days
        if self.hass.states.is_state("input_boolean.school_api", "off"):
            return {}
        if self.hass.config.country != "FR" and not self._setting("school_academy", ""):
            return {}
        # A school year begins in September, but its summer break may extend into September.
        start_year = first.year - int(school and first.month <= 9)
        end_year = last.year - int(school and last.month < 9)
        years = range(start_year, end_year + 1)
        results = await asyncio.gather(*(self._official(year, school) for year in years))
        return {day: title for result in results for day, title in result.items() if first <= day <= last}

    async def apply(self, meals: dict[date, Meal]) -> None:
        """Hide dishes on closures and give a reason even when the portal has no row."""
        today = dt_util.now().date()
        first = min(today, max(today - timedelta(days=14), min(meals, default=today)))
        last = min(today + timedelta(days=366), max(today + timedelta(days=14), max(meals, default=today)))
        school, holidays = await asyncio.gather(self._source(True, first, last), self._source(False, first, last))
        for day, reason in (school | holidays).items():
            meal = meals.setdefault(day, Meal(day=day))
            if not meal.closed or day in holidays:
                meal.closed = reason
            meal.dishes.clear()
