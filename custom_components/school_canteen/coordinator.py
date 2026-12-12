"""Data update coordinator: the menus of the followed school's sector."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ApiError, Meal, RennesCanteenApi, School
from .const import (
    CITY_LA_ROCHELLE,
    CITY_RENNES,
    CITY_TOULOUSE,
    CONF_CITY,
    CONF_KIND,
    CONF_SCHOOL_ID,
    CONF_SCHOOL_NAME,
    CONF_SECTOR,
    CONF_SNACK,
    DAYS_PAST,
    DOMAIN,
    SNACK_AUTO,
    UPDATE_INTERVAL,
)
from .larochelle import LaRochelleCanteenApi
from .toulouse import ToulouseCanteenApi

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
        self.api = RennesCanteenApi(session)
        self.toulouse = ToulouseCanteenApi(session)
        self.la_rochelle = LaRochelleCanteenApi(session)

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

    async def _async_update_data(self) -> CanteenData:
        since = dt_util.now().date() - timedelta(days=DAYS_PAST)
        if self.city == CITY_TOULOUSE:
            # One menu for the whole city: the "school" is the population followed.
            school = self.stored_school
            try:
                meals = await self.toulouse.async_meals(school.kind, since)
            except ApiError as err:
                raise UpdateFailed(str(err)) from err
            return CanteenData(school=school, meals={meal.day: meal for meal in meals})
        if self.city == CITY_LA_ROCHELLE:
            # The school kitchen and the kind of pupils followed, as chosen.
            school = self.stored_school
            try:
                meals = await self.la_rochelle.async_meals(school, since)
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
