"""The card: served by the integration, added to the dashboard resources, dropped with the last school."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import HomeAssistant

from custom_components.school_canteen.const import CARD_URL, VERSION
from custom_components.school_canteen.frontend import (
    CARD_PATH,
    async_register_resource,
    async_remove_resource,
    async_setup_frontend,
)

URL = f"{CARD_URL}?v={VERSION}"


class Resources:
    """Stand-in for the dashboard resources collection (storage mode)."""

    def __init__(self, items: list[dict] | None = None) -> None:
        self.items = {str(i): {"id": str(i), **item} for i, item in enumerate(items or [])}

    async def async_get_info(self) -> dict:
        return {}

    def async_items(self) -> list[dict]:
        return list(self.items.values())

    async def async_create_item(self, data: dict) -> None:
        key = str(len(self.items) + 10)
        self.items[key] = {"id": key, "type": data["res_type"], "url": data["url"]}

    async def async_update_item(self, item_id: str, data: dict) -> None:
        self.items[item_id]["url"] = data["url"]

    async def async_delete_item(self, item_id: str) -> None:
        del self.items[item_id]


def _lovelace(hass: HomeAssistant, resources: Resources, mode: str = "storage") -> None:
    hass.data["lovelace"] = SimpleNamespace(resource_mode=mode, resources=resources)


def test_card_ships() -> None:
    assert CARD_PATH.is_file()
    assert f"SCHOOL_CANTEEN_CARD_VERSION = '{VERSION}'" in CARD_PATH.read_text(encoding="utf-8")


async def test_resource_added(hass: HomeAssistant) -> None:
    resources = Resources()
    _lovelace(hass, resources)
    assert await async_register_resource(hass)
    assert [item["url"] for item in resources.async_items()] == [URL]


async def test_resource_updated_and_deduplicated(hass: HomeAssistant) -> None:
    resources = Resources([{"url": f"{CARD_URL}?v=0.9.0"}, {"url": CARD_URL}, {"url": "/local/other.js"}])
    _lovelace(hass, resources)
    assert await async_register_resource(hass)
    assert sorted(item["url"] for item in resources.async_items()) == ["/local/other.js", URL]


async def test_yaml_mode_loads_on_every_page(hass: HomeAssistant) -> None:
    _lovelace(hass, Resources(), mode="yaml")
    hass.config.components.add("frontend")
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    with patch("homeassistant.components.frontend.add_extra_js_url") as extra:
        await async_setup_frontend(hass)
    static = hass.http.async_register_static_paths
    assert static.call_args.args[0][0].url_path == CARD_URL
    extra.assert_called_once_with(hass, URL)


async def test_resource_removed(hass: HomeAssistant) -> None:
    resources = Resources([{"url": URL}, {"url": "/local/other.js"}])
    _lovelace(hass, resources)
    await async_remove_resource(hass)
    assert [item["url"] for item in resources.async_items()] == ["/local/other.js"]


async def test_last_school_removed(hass: HomeAssistant, portal, entry) -> None:
    resources = Resources()
    _lovelace(hass, resources)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert [item["url"] for item in resources.async_items()] == [URL]
    assert await hass.config_entries.async_remove(entry.entry_id)
    assert resources.async_items() == []
