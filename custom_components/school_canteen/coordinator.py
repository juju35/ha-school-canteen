"""Data update coordinator: the menus of the followed school's sector."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ApiError, Meal, RennesCanteenApi, School
from .closures import Closures
from .const import (
    CITY_LA_ROCHELLE,
    CITY_RENNES,
    CITY_TOULOUSE,
    CONF_CITY,
    CONF_CSV_URL,
    CONF_KIND,
    CONF_PUBLISHER,
    CONF_RESTAURANT,
    CONF_SCHOOL_ID,
    CONF_SCHOOL_NAME,
    CONF_SECTOR,
    CONF_SNACK,
    DAYS_PAST,
    DOMAIN,
    SCDL_CITIES,
    SNACK_AUTO,
    SOURCE_DOWN_ISSUE_AFTER,
    UPDATE_INTERVAL,
)
from .scdl import CSV_URL as LA_ROCHELLE_CSV_URL
from .scdl import PORTAL_URL as LA_ROCHELLE_PORTAL_URL
from .scdl import ScdlCanteenApi
from .toulouse import PORTAL_URL as TOULOUSE_PORTAL_URL
from .toulouse import ToulouseCanteenApi

RENNES_PORTAL_URL = "https://data.rennesmetropole.fr/explore/dataset/menus-cantines/"

_LOGGER = logging.getLogger(__name__)

type CanteenConfigEntry = ConfigEntry[CanteenCoordinator]


@dataclass
class CanteenData:
    """The school as the portal knows it now, and the meals of its sector around today."""

    school: School
    meals: dict[date, Meal] = field(default_factory=dict)

    def meal(self, day: date) -> Meal | None:
        return self.meals.get(day)

    def served_after(self, day: date) -> list[Meal]:
        """Days with a lunch strictly after a day, in order."""
        return [meal for meal_day, meal in sorted(self.meals.items()) if meal_day > day and meal.served]


class CanteenCoordinator(DataUpdateCoordinator[CanteenData]):
    """Reads the school (for its current sector) then the menus of that sector."""

    config_entry: CanteenConfigEntry

    def __init__(self, hass: HomeAssistant, entry: CanteenConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        session = async_get_clientsession(hass)
        self.city = entry.data.get(CONF_CITY, CITY_RENNES)
        self.closures = Closures(hass, self.city)
        self.api = RennesCanteenApi(session)
        self.toulouse = ToulouseCanteenApi(session)
        # A "menus collectifs" file: the address set in the options, else the one chosen (La Rochelle's by default).
        self.csv_url: str | None = None
        self.scdl: ScdlCanteenApi | None = None
        if self.city in SCDL_CITIES:
            self.csv_url = entry.options.get(CONF_CSV_URL) or entry.data.get(CONF_CSV_URL) or LA_ROCHELLE_CSV_URL
            page = LA_ROCHELLE_PORTAL_URL if self.city == CITY_LA_ROCHELLE else None
            self.scdl = ScdlCanteenApi(session, self.csv_url, page)
        # First failed update of a run of failures, to raise a repair issue when the source stays down.
        self._failing_since: datetime | None = None

    @property
    def stored_school(self) -> School:
        """The school as it was chosen, used when the portal no longer lists it."""
        data = self.config_entry.data
        return School(data[CONF_SCHOOL_ID], data[CONF_SCHOOL_NAME], data[CONF_SECTOR], data[CONF_KIND])

    @property
    def snack_kind(self) -> str:
        """Which snack the "snack" course shows: the option, else the school's kind."""
        snack = self.config_entry.options.get(CONF_SNACK, SNACK_AUTO)
        school = self.data.school if self.data else self.stored_school
        return school.kind if snack == SNACK_AUTO else snack

    @property
    def publisher(self) -> tuple[str, str]:
        """Who publishes the menus followed, and where."""
        if self.city == CITY_TOULOUSE:
            return "Ville de Toulouse", TOULOUSE_PORTAL_URL
        if self.city == CITY_LA_ROCHELLE:
            return "Ville de La Rochelle", LA_ROCHELLE_PORTAL_URL
        if self.scdl is not None:
            return self.config_entry.data.get(CONF_PUBLISHER) or "Open data", self.scdl.csv_url
        return "Ville de Rennes", RENNES_PORTAL_URL

    @property
    def issue_id(self) -> str:
        return f"source_unreachable_{self.config_entry.entry_id}"

    async def _async_update_data(self) -> CanteenData:
        try:
            data = await self._async_fetch()
        except UpdateFailed:
            now = dt_util.utcnow()
            self._failing_since = self._failing_since or now
            if now - self._failing_since >= SOURCE_DOWN_ISSUE_AFTER:
                self._raise_issue()
            raise
        await self.closures.apply(data.meals)
        self._failing_since = None
        ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
        return data

    def _raise_issue(self) -> None:
        """The menus of this school have been unreachable for a day: say so in Settings → Repairs."""
        publisher, url = self.publisher
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self.issue_id,
            is_fixable=False,
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="source_unreachable",
            translation_placeholders={"school": self.config_entry.title, "publisher": publisher, "url": url},
            learn_more_url=url,
        )

    async def _async_fetch(self) -> CanteenData:
        since = dt_util.now().date() - timedelta(days=DAYS_PAST)
        if self.city == CITY_TOULOUSE:
            # One menu for the whole city: the "school" is the population followed.
            school = self.stored_school
            try:
                meals = await self.toulouse.async_meals(school.kind, since)
            except ApiError as err:
                raise UpdateFailed(str(err)) from err
            return CanteenData(school=school, meals={meal.day: meal for meal in meals})
        if self.scdl is not None:
            # The school kitchen and the kind of pupils followed, as chosen.
            school = self.stored_school
            data = self.config_entry.data
            try:
                key = data.get(CONF_RESTAURANT) or str(data[CONF_SCHOOL_ID])
                meals = await self.scdl.async_meals(key, school.kind, since)
            except ApiError as err:
                raise UpdateFailed(str(err)) from err
            return CanteenData(school=school, meals={meal.day: meal for meal in meals})
        try:
            school = await self.api.async_school(self.config_entry.data[CONF_SCHOOL_ID])
            if school is None:
                _LOGGER.warning("%s is no longer listed by the portal: keeping sector %s", *self._stored())
                school = self.stored_school
            meals = await self.api.async_meals(school.sector, since)
        except ApiError as err:
            raise UpdateFailed(str(err)) from err
        return CanteenData(school=school, meals={meal.day: meal for meal in meals})

    def _stored(self) -> tuple[str, int]:
        school = self.stored_school
        return school.name, school.sector
