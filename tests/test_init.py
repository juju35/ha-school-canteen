"""Setup, sensors, calendar, options and day change."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, HomeAssistant, SupportsResponse
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import CONF_SNACK, DOMAIN
from custom_components.school_canteen.diagnostics import async_get_config_entry_diagnostics

from .conftest import MENUS_URL, SCHOOLS_URL


def _entity(hass: HomeAssistant, platform: str, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"rennes_4752_{key}")
    assert entity_id
    return entity_id


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


@pytest.fixture
async def friday(freezer: FrozenDateTimeFactory, hass: HomeAssistant) -> FrozenDateTimeFactory:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2027, 3, 12, 9, 0, tzinfo=dt_util.get_default_time_zone()))
    return freezer


async def test_today_and_next(hass: HomeAssistant, portal, entry, friday) -> None:
    await _setup(hass, entry)
    today = hass.states.get(_entity(hass, "sensor", "today"))
    assert today.state == "Rougail saucisse"
    assert today.attributes["date"] == "2027-03-12"
    assert today.attributes["starter"] == "Carotte râpées miel"
    # A kindergarten shows the kindergarten snack.
    assert today.attributes["snack"] == "Pain / Beurre Corbeille de fruits Lait ou fromage"
    assert today.attributes["day_comment"] == "Reprise"
    assert today.attributes["labels"] == ["organic", "eu_dairy", "eu_fruit_vegetable"]
    assert not today.attributes["vegetarian"]

    upcoming = hass.states.get(_entity(hass, "sensor", "next"))
    assert upcoming.state == "Boulettes de lentilles"
    assert upcoming.attributes["date"] == "2027-03-15"
    assert upcoming.attributes["vegetarian"]
    # The public holiday has no lunch: the list skips it.
    assert [meal["date"] for meal in upcoming.attributes["upcoming"]] == ["2027-03-15", "2027-03-17"]


async def test_week(hass: HomeAssistant, portal, entry, friday) -> None:
    """Monday to Friday of the week, for the card; the coming week on weekends."""
    await _setup(hass, entry)
    week = hass.states.get(_entity(hass, "sensor", "today")).attributes["week"]
    assert [day["date"] for day in week] == ["2027-03-08", "2027-03-09", "2027-03-10", "2027-03-11", "2027-03-12"]
    assert [day["served"] for day in week] == [False, False, False, False, True]
    assert week[4]["main"] == "Rougail saucisse"
    friday.move_to(datetime(2027, 3, 13, 10, 0, tzinfo=dt_util.get_default_time_zone()))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    today = hass.states.get(_entity(hass, "sensor", "today"))
    # Saturday: no menu, but the day is given for the card.
    assert today.state == "unknown"
    assert (today.attributes["date"], today.attributes["served"]) == ("2027-03-13", False)
    week = today.attributes["week"]
    assert week[0]["date"] == "2027-03-15"
    assert [day["served"] for day in week] == [True, False, True, False, False]
    assert week[1]["closed_reason"] == "Férié"


async def test_school_looked_up_by_id(hass: HomeAssistant, portal, entry, friday) -> None:
    """The school's sector is read again, and the menus of that sector are asked for."""
    await _setup(hass, entry)
    queries = [call[1].query for call in portal.mock_calls]
    assert queries[0]["where"] == "id_sitorg=4752"
    assert queries[1]["where"].startswith("secteur=2 and date>=date'2027-02-26'")


async def test_day_without_lunch(hass: HomeAssistant, portal, entry, friday) -> None:
    await _setup(hass, entry)
    friday.move_to(datetime(2027, 3, 16, 0, 0, 10, tzinfo=dt_util.get_default_time_zone()))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    today = hass.states.get(_entity(hass, "sensor", "today"))
    assert today.state == "unknown"
    assert today.attributes["closed_reason"] == "Férié"
    assert today.attributes["main"] is None
    assert hass.states.get(_entity(hass, "sensor", "next")).attributes["date"] == "2027-03-17"


async def test_snack_option(hass: HomeAssistant, portal, entry, friday) -> None:
    await _setup(hass, entry)
    hass.config_entries.async_update_entry(entry, options={CONF_SNACK: "elementary"})
    await hass.async_block_till_done()
    assert hass.states.get(_entity(hass, "sensor", "today")).attributes["snack"] == "Pain Fagot et Froment Clémentines"


async def test_calendar(hass: HomeAssistant, portal, entry, friday) -> None:
    await _setup(hass, entry)
    entity_id = _entity(hass, "calendar", "menu")
    state = hass.states.get(entity_id)
    assert state.attributes["message"] == "Rougail saucisse"
    assert state.attributes["all_day"]
    start = dt_util.start_of_local_day(dt_util.now()) - timedelta(days=1)
    result = await hass.services.async_call(
        "calendar",
        "get_events",
        {"entity_id": entity_id, "start_date_time": start, "end_date_time": start + timedelta(days=7)},
        blocking=True,
        return_response=True,
    )
    events = result[entity_id]["events"]
    assert [event["start"] for event in events] == ["2027-03-12", "2027-03-15", "2027-03-17"]
    assert "Starter: Carotte râpées miel" in events[0]["description"]
    assert "Snack: Pain / Beurre" in events[0]["description"]


async def test_update_failure(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry, friday) -> None:
    aioclient_mock.get(SCHOOLS_URL, status=503)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_school_gone(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry, friday) -> None:
    """A school the portal no longer lists keeps the sector it was added with."""
    aioclient_mock.get(SCHOOLS_URL, json={"total_count": 0, "results": []})
    aioclient_mock.get(MENUS_URL, json={"total_count": 0, "results": []})
    await _setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert aioclient_mock.mock_calls[1][1].query["where"].startswith("secteur=2 ")


async def test_unload_and_diagnostics(hass: HomeAssistant, portal, entry, friday) -> None:
    await _setup(hass, entry)
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["school"]["sector"] == 2
    assert diagnostics["snack_kind"] == "kindergarten"
    assert [meal["day"] for meal in diagnostics["meals"]] == ["2027-03-12", "2027-03-15", "2027-03-16", "2027-03-17"]
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_menus_read_again_once_started(hass: HomeAssistant, portal, entry, friday) -> None:
    """During the start the calendars may not be loaded yet: the closures are read again after it."""
    hass.set_state(CoreState.starting)
    await _setup(hass, entry)
    assert hass.states.get(_entity(hass, "sensor", "next")).attributes["date"] == "2027-03-15"

    async def events(call):
        rows = [{"start": "2027-03-15", "end": "2027-03-16", "summary": "Pont"}]
        return {call.data["entity_id"]: {"events": rows}}

    hass.services.async_register("calendar", "get_events", events, supports_response=SupportsResponse.ONLY)
    hass.states.async_set("calendar.vacances_scolaires", "off")
    hass.set_state(CoreState.running)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STARTED)
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=15))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(_entity(hass, "sensor", "next")).attributes["date"] == "2027-03-17"
