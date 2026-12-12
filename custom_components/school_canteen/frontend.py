"""Serve the School Canteen card and load it on every dashboard.

The card file ships in ``frontend/``. It is added to Settings → Dashboards → Resources when the dashboards keep their
resources in storage (the default); in YAML mode it is loaded on every page instead.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.components.http import StaticPathConfig
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant

from .const import CARD_FILE, CARD_URL, VERSION

_LOGGER = logging.getLogger(__name__)

CARD_PATH = Path(__file__).parent / "frontend" / CARD_FILE


def _storage_resources(hass: HomeAssistant) -> Any | None:
    """The dashboard resources collection when it is editable from the UI.

    hass.data["lovelace"] is a dict before 2025.2, then a dataclass whose `mode` field became `resource_mode` in 2026.2.
    """
    lovelace = hass.data.get("lovelace")
    if isinstance(lovelace, dict):
        mode, resources = lovelace.get("resource_mode", lovelace.get("mode")), lovelace.get("resources")
    else:
        mode = getattr(lovelace, "resource_mode", getattr(lovelace, "mode", None))
        resources = getattr(lovelace, "resources", None)
    return resources if mode == "storage" else None


async def async_register_resource(hass: HomeAssistant) -> bool:
    """Add or update the card in the dashboard resources; False when they are not editable."""
    resources = _storage_resources(hass)
    if resources is None:
        return False
    url = f"{CARD_URL}?v={VERSION}"
    try:
        await resources.async_get_info()  # loads the collection from storage
        existing = [item for item in resources.async_items() if item.get("url", "").split("?")[0] == CARD_URL]
        if not existing:
            await resources.async_create_item({"res_type": "module", "url": url})
            return True
        if existing[0]["url"] != url:
            await resources.async_update_item(existing[0]["id"], {"res_type": "module", "url": url})
        for duplicate in existing[1:]:
            await resources.async_delete_item(duplicate["id"])
    except Exception:  # noqa: BLE001 - never block the integration on the card
        _LOGGER.exception("Could not register the School Canteen card as a dashboard resource")
        return False
    return True


async def async_remove_resource(hass: HomeAssistant) -> None:
    """Drop the card from the dashboard resources (last school removed)."""
    if (resources := _storage_resources(hass)) is None:
        return
    for item in list(resources.async_items()):
        if item.get("url", "").split("?")[0] == CARD_URL:
            await resources.async_delete_item(item["id"])


async def async_setup_frontend(hass: HomeAssistant) -> None:
    """Serve the card, then register it once Home Assistant has started (the dashboards are loaded by then)."""
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(CARD_PATH), True)])

    async def _register(_: Event | None = None) -> None:
        if await async_register_resource(hass):
            return
        if "frontend" in hass.config.components:
            # Dashboard resources in YAML mode: load the card on every page instead.
            from homeassistant.components.frontend import add_extra_js_url  # noqa: PLC0415

            add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}")

    if hass.state is CoreState.running:
        await _register()
    else:
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _register)
