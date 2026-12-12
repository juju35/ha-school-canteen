"""Config flow: pick the school to follow; options: which afternoon snack to show."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import ApiError, RennesCanteenApi, School
from .const import (
    CITIES,
    CITY_RENNES,
    CITY_TOULOUSE,
    CONF_CITY,
    CONF_KIND,
    CONF_SCHOOL_ID,
    CONF_SCHOOL_NAME,
    CONF_SECTOR,
    CONF_SNACK,
    DOMAIN,
    KIND_ELEMENTARY,
    KIND_KINDERGARTEN,
    SNACK_AUTO,
    SNACK_CHOICES,
)

TOULOUSE_TITLES = {KIND_KINDERGARTEN: "Toulouse – maternelles", KIND_ELEMENTARY: "Toulouse – élémentaires"}


def unique_id(school_id: int) -> str:
    return f"rennes_{school_id}"


class SchoolCanteenConfigFlow(ConfigFlow, domain=DOMAIN):
    """One entry per followed school (Rennes) or city-wide menu (Toulouse)."""

    VERSION = 1

    def __init__(self) -> None:
        self._schools: dict[str, School] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The city of the school."""
        if user_input is not None:
            if user_input[CONF_CITY] == CITY_TOULOUSE:
                return await self.async_step_toulouse()
            return await self.async_step_school()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CITY, default=CITY_RENNES): SelectSelector(
                        SelectSelectorConfig(options=CITIES, translation_key=CONF_CITY)
                    )
                }
            ),
        )

    async def async_step_toulouse(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Toulouse publishes one menu for every kindergarten and one for every elementary school."""
        if user_input is not None:
            kind = user_input[CONF_KIND]
            await self.async_set_unique_id(f"{CITY_TOULOUSE}_{kind}")
            self._abort_if_unique_id_configured()
            title = TOULOUSE_TITLES[kind]
            return self.async_create_entry(
                title=title,
                data={
                    CONF_CITY: CITY_TOULOUSE,
                    CONF_SCHOOL_ID: 0,
                    CONF_SCHOOL_NAME: title,
                    CONF_SECTOR: 0,
                    CONF_KIND: kind,
                },
            )
        return self.async_show_form(
            step_id="toulouse",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_KIND, default=KIND_ELEMENTARY): SelectSelector(
                        SelectSelectorConfig(options=[KIND_KINDERGARTEN, KIND_ELEMENTARY], translation_key=CONF_KIND)
                    )
                }
            ),
        )

    async def async_step_school(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """A school of Rennes."""
        if not self._schools:
            try:
                schools = await RennesCanteenApi(async_get_clientsession(self.hass)).async_schools()
            except ApiError:
                return self.async_abort(reason="cannot_connect")
            if not schools:
                return self.async_abort(reason="no_schools")
            self._schools = {str(school.id): school for school in schools}

        if user_input is not None:
            school = self._schools[user_input[CONF_SCHOOL_ID]]
            await self.async_set_unique_id(unique_id(school.id))
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=school.name,
                data={
                    CONF_CITY: CITY_RENNES,
                    CONF_SCHOOL_ID: school.id,
                    CONF_SCHOOL_NAME: school.name,
                    CONF_SECTOR: school.sector,
                    CONF_KIND: school.kind,
                },
            )

        followed = {entry.unique_id for entry in self._async_current_entries()}
        options = [
            SelectOptionDict(value=key, label=school.name)
            for key, school in self._schools.items()
            if unique_id(school.id) not in followed
        ]
        if not options:
            return self.async_abort(reason="already_configured")
        return self.async_show_form(
            step_id="school",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCHOOL_ID): SelectSelector(
                        SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN, sort=True)
                    )
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return SchoolCanteenOptionsFlow()


class SchoolCanteenOptionsFlow(OptionsFlow):
    """Which snack the "snack" course shows (kindergarten and elementary pupils get different ones)."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(CONF_SNACK, SNACK_AUTO)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SNACK, default=current): SelectSelector(
                        SelectSelectorConfig(options=SNACK_CHOICES, translation_key=CONF_SNACK)
                    )
                }
            ),
        )
