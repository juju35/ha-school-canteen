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
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import ApiError, RennesCanteenApi, School
from .const import (
    CITIES,
    CITY_LA_ROCHELLE,
    CITY_OTHER,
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
    DOMAIN,
    KIND_ELEMENTARY,
    KIND_KINDERGARTEN,
    SCDL_CITIES,
    SNACK_AUTO,
    SNACK_CHOICES,
)
from .scdl import CSV_URL as LA_ROCHELLE_CSV_URL
from .scdl import PORTAL_URL as LA_ROCHELLE_PAGE
from .scdl import Kitchen, ScdlCanteenApi

TOULOUSE_TITLES = {KIND_KINDERGARTEN: "Toulouse – maternelles", KIND_ELEMENTARY: "Toulouse – élémentaires"}
KIND_NAMES = {KIND_KINDERGARTEN: "maternelle", KIND_ELEMENTARY: "élémentaire"}


def unique_id(school_id: int) -> str:
    return f"rennes_{school_id}"


def kitchen_id(city: str, kitchen: Kitchen) -> str:
    """La Rochelle: `la_rochelle_<kitchen>_<kind>`; another town: also its SIREN/SIRET, or name."""
    if city == CITY_LA_ROCHELLE:
        return f"{city}_{kitchen.key}_{kitchen.kind}"
    town = kitchen.publisher_id or kitchen.publisher or "town"
    return f"{city}_{town}_{kitchen.key}_{kitchen.kind}".lower().replace(" ", "_")


URL_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.URL))


class SchoolCanteenConfigFlow(ConfigFlow, domain=DOMAIN):
    """One entry per followed school (Rennes) or city-wide menu (Toulouse)."""

    VERSION = 1

    def __init__(self) -> None:
        self._schools: dict[str, School] = {}
        self._kitchens: dict[str, Kitchen] = {}
        self._city = CITY_LA_ROCHELLE
        self._csv_url = LA_ROCHELLE_CSV_URL

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """The city of the school."""
        if user_input is not None:
            if user_input[CONF_CITY] == CITY_TOULOUSE:
                return await self.async_step_toulouse()
            if user_input[CONF_CITY] == CITY_LA_ROCHELLE:
                return await self.async_step_kitchen()
            if user_input[CONF_CITY] == CITY_OTHER:
                return await self.async_step_other()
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

    async def async_step_other(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Another town: the address of its file in the national "menus collectifs" format."""
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_CSV_URL].strip()
            try:
                kitchens = await ScdlCanteenApi(async_get_clientsession(self.hass), url).async_kitchens()
            except ApiError:
                errors["base"] = "invalid_file"
            else:
                if kitchens:
                    self._city, self._csv_url = CITY_OTHER, url
                    self._kitchens = {kitchen_id(CITY_OTHER, kitchen): kitchen for kitchen in kitchens}
                    return await self.async_step_kitchen()
                errors["base"] = "no_kitchens"
        return self.async_show_form(
            step_id="other",
            data_schema=vol.Schema({vol.Required(CONF_CSV_URL): URL_SELECTOR}),
            errors=errors,
        )

    async def async_step_kitchen(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """A school kitchen of the town, for its kindergarten or its elementary pupils."""
        if not self._kitchens:
            api = ScdlCanteenApi(async_get_clientsession(self.hass), LA_ROCHELLE_CSV_URL, LA_ROCHELLE_PAGE)
            try:
                kitchens = await api.async_kitchens()
            except ApiError:
                return self.async_abort(reason="cannot_connect")
            if not kitchens:
                return self.async_abort(reason="no_schools")
            self._kitchens = {kitchen_id(CITY_LA_ROCHELLE, kitchen): kitchen for kitchen in kitchens}

        if user_input is not None:
            key = user_input[CONF_SCHOOL_ID]
            kitchen = self._kitchens[key]
            await self.async_set_unique_id(key)
            self._abort_if_unique_id_configured()
            title = f"{kitchen.name} – {KIND_NAMES[kitchen.kind]}"
            data = {
                CONF_CITY: self._city,
                CONF_SCHOOL_ID: int(kitchen.key) if kitchen.key.isdigit() else 0,
                CONF_RESTAURANT: kitchen.key,
                CONF_SCHOOL_NAME: title,
                CONF_SECTOR: 0,
                CONF_KIND: kitchen.kind,
                CONF_PUBLISHER: kitchen.publisher,
            }
            if self._city == CITY_OTHER:
                data[CONF_CSV_URL] = self._csv_url
            return self.async_create_entry(title=title, data=data)

        followed = {entry.unique_id for entry in self._async_current_entries()}
        options = [
            SelectOptionDict(value=key, label=f"{kitchen.name} – {KIND_NAMES[kitchen.kind]}")
            for key, kitchen in self._kitchens.items()
            if key not in followed
        ]
        if not options:
            return self.async_abort(reason="already_configured")
        return self.async_show_form(
            step_id="kitchen",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCHOOL_ID): SelectSelector(
                        SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN, sort=True)
                    )
                }
            ),
            description_placeholders={"town": self._kitchens[next(iter(self._kitchens))].publisher or self._city},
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
    """Which snack the "snack" course shows; for a "menus collectifs" file, the address to read it from."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        scdl = self.config_entry.data.get(CONF_CITY) in SCDL_CITIES
        errors: dict[str, str] = {}
        if user_input is not None:
            url = (user_input.get(CONF_CSV_URL) or "").strip()
            options = {CONF_SNACK: user_input[CONF_SNACK]}
            if url and not url.startswith(("https://", "http://")):
                errors[CONF_CSV_URL] = "invalid_url"
            else:
                if url:
                    # Empty: back to the address chosen when the school was added (La Rochelle's is found again).
                    options[CONF_CSV_URL] = url
                return self.async_create_entry(data=options)
        current = self.config_entry.options.get(CONF_SNACK, SNACK_AUTO)
        schema: dict[Any, Any] = {
            vol.Required(CONF_SNACK, default=current): SelectSelector(
                SelectSelectorConfig(options=SNACK_CHOICES, translation_key=CONF_SNACK)
            )
        }
        if scdl:
            url = self.config_entry.options.get(CONF_CSV_URL, "")
            schema[vol.Optional(CONF_CSV_URL, description={"suggested_value": url})] = URL_SELECTOR
        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema), errors=errors)
