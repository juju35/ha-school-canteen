"""Calendar precedence, French date boundaries and outage handling."""

from datetime import date
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant, SupportsResponse
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.api import Dish, Meal
from custom_components.school_canteen.closures import HOLIDAYS, SCHOOLS, Closures, school_days

BRIDGE = {
    "description": "Pont de l'Ascension",
    "start_date": "2027-05-06T22:00:00+00:00",
    "end_date": "2027-05-06T22:00:00+00:00",
}
DAY = date(2027, 5, 7)


def test_ministry_dates() -> None:
    """The UTC day before is not the local holiday. Staff events do not close school."""
    rows = [BRIDGE, {**BRIDGE, "population": "Enseignants", "description": "Vacances d’été"}]
    assert school_days(rows) == {DAY: "Pont de l'Ascension"}


def test_ministry_break_ends_on_resumption_day() -> None:
    """Classes resume on the end date of a break: lunch is served that day."""
    christmas = {
        "description": "Vacances de Noël",
        "start_date": "2026-12-18T23:00:00+00:00",
        "end_date": "2027-01-03T23:00:00+00:00",
    }
    days = school_days([christmas])
    assert min(days) == date(2026, 12, 19)
    assert max(days) == date(2027, 1, 3)


@pytest.mark.freeze_time("2027-05-06 10:00:00")
async def test_calendar_precedence(hass: HomeAssistant) -> None:
    """An empty holiday calendar is authoritative, the school event ends exclusively."""
    hass.states.async_set("input_text.school_calendar", "calendar.custom")
    hass.states.async_set("calendar.custom", "off")
    hass.states.async_set("calendar.france", "off")
    resolver = Closures(hass, "rennes")
    meals = {DAY: Meal(DAY, {"main": Dish("Chili")})}

    async def events(call):
        data = call.data
        entity = data["entity_id"]
        row = {"start": "2027-05-07", "end": "2027-05-08", "summary": "Pont"}
        return {entity: {"events": [row] if entity == "calendar.custom" else []}}

    hass.services.async_register("calendar", "get_events", events, supports_response=SupportsResponse.ONLY)
    with patch.object(resolver, "_official", AsyncMock()) as api:
        await resolver.apply(meals)
        api.assert_not_awaited()
    assert not meals[DAY].served
    assert meals[DAY].closed_reason == "Pont"
    assert date(2027, 5, 8) not in meals


@pytest.mark.freeze_time("2027-05-06 10:00:00")
async def test_official_cache(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """A closure without a published menu still carries its reason."""
    hass.states.async_set("input_text.school_academy", "Rennes")
    aioclient_mock.get(SCHOOLS, json={"results": [BRIDGE]})
    aioclient_mock.get(f"{HOLIDAYS}/metropole/2027.json", json={"2027-05-06": "Ascension"})
    resolver = Closures(hass, "rennes")
    meals = {}
    await resolver.apply(meals)
    assert meals[DAY].closed_reason == "Pont de l'Ascension"
    assert meals[date(2027, 5, 6)].closed_reason == "Férié"
    count = len(aioclient_mock.mock_calls)
    await resolver.apply({})
    assert len(aioclient_mock.mock_calls) == count


async def test_failed_calendar(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """An upstream error must not take down the municipal menu."""
    hass.states.async_set("input_text.school_academy", "Rennes")
    aioclient_mock.get(SCHOOLS, status=503)
    resolver = Closures(hass, "rennes")
    assert await resolver._official(2026, True) == {}
