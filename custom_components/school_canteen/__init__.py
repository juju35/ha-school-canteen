"""School canteen menus of the kindergartens and elementary schools of Rennes.

The menus come from the Rennes Métropole open data portal: one entry per followed school, whose
supply sector decides the menus it serves.
"""

from __future__ import annotations

from datetime import datetime

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_change

from .coordinator import CanteenConfigEntry, CanteenCoordinator

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: CanteenConfigEntry) -> bool:
    """Set up a followed school."""
    coordinator = CanteenCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    @callback
    def _new_day(_now: datetime) -> None:
        """Today's and the next lunch move at midnight, without a new download."""
        coordinator.async_update_listeners()

    entry.async_on_unload(async_track_time_change(hass, _new_day, hour=0, minute=0, second=5))
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _options_updated(hass: HomeAssistant, entry: CanteenConfigEntry) -> None:
    """The snack option changes the states: write them again."""
    entry.runtime_data.async_update_listeners()


async def async_unload_entry(hass: HomeAssistant, entry: CanteenConfigEntry) -> bool:
    """Unload a followed school."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
