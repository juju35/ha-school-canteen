"""School canteen menus of French towns publishing them as open data.

Rennes (one entry per school, whose supply sector decides its menus), Toulouse (one menu per kind of pupils for the
whole city), La Rochelle and any town publishing the national "menus collectifs" format (one entry per school kitchen
and kind of pupils).
"""

from __future__ import annotations

from datetime import datetime

from homeassistant.const import Platform
from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .const import CONF_CSV_URL, DOMAIN
from .coordinator import CanteenConfigEntry, CanteenCoordinator
from .frontend import async_register_resource, async_remove_resource, async_setup_frontend

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the card and load it on every dashboard."""
    await async_setup_frontend(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: CanteenConfigEntry) -> bool:
    """Set up a followed school."""
    if hass.state is CoreState.running:
        # async_setup runs once per start: after the last school was removed (which drops the card resource)
        # and one is added again, the resource has to come back without a restart.
        await async_register_resource(hass)
    coordinator = CanteenCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    @callback
    def _new_day(_now: datetime) -> None:
        """Today's and the next lunch move at midnight, without a new download."""
        coordinator.async_update_listeners()

    if hass.state is not CoreState.running:

        async def _started(_hass: HomeAssistant) -> None:
            """The closure calendars may load after this integration: read them once everything is up."""
            await coordinator.async_request_refresh()

        entry.async_on_unload(async_at_started(hass, _started))

    entry.async_on_unload(async_track_time_change(hass, _new_day, hour=0, minute=0, second=5))
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _options_updated(hass: HomeAssistant, entry: CanteenConfigEntry) -> None:
    """The snack option changes the states: write them again; a new file address needs a reload."""
    coordinator = entry.runtime_data
    if coordinator.scdl is not None and entry.options.get(CONF_CSV_URL, coordinator.csv_url) != coordinator.csv_url:
        hass.config_entries.async_schedule_reload(entry.entry_id)
        return
    coordinator.async_update_listeners()


async def async_unload_entry(hass: HomeAssistant, entry: CanteenConfigEntry) -> bool:
    """Unload a followed school."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: CanteenConfigEntry) -> None:
    """Drop the card resource once the last followed school is removed."""
    if not [other for other in hass.config_entries.async_entries(DOMAIN) if other.entry_id != entry.entry_id]:
        await async_remove_resource(hass)
