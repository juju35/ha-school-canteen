"""Toulouse: parsing of the city-wide menus, the portal and its data.gouv.fr copy, and a followed menu."""

from __future__ import annotations

from datetime import date, datetime

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import DOMAIN
from custom_components.school_canteen.toulouse import ToulouseCanteenApi, parse_rows, tidy

from .conftest import TOULOUSE_PORTAL, TOULOUSE_TABULAR, toulouse_portal_rows, toulouse_rows


def test_tidy() -> None:
    assert tidy("ROULE AU FROMAGE") == "Roule au fromage"
    assert tidy("POTAGE POIREAU POMME DE TERRE/emmenthal râpé") == "Potage poireau pomme de terre/emmenthal râpé"
    assert tidy("  FRITES   AU FOUR ") == "Frites au four"
    assert tidy("Yaourt nature") == "Yaourt nature"
    assert tidy("") is None
    assert tidy(None) is None


def test_elementary_menu() -> None:
    meals = {meal.day: meal for meal in parse_rows(toulouse_rows(), "elementary")}
    assert sorted(meals) == [date(2026, 12, 14), date(2026, 12, 15), date(2026, 12, 16)]
    tuesday = meals[date(2026, 12, 15)]
    names = {course: dish.name for course, dish in tuesday.dishes.items()}
    # Two starters and two main courses: the choices of the day, joined.
    assert names["starter"] == "Rillettes de la mer / Pate gascon"
    assert names["main"] == "Pepites lingot sauce bolo / Blanquette de mouton"
    assert names["side"] == "Frites au four"
    assert names["dairy"] == "Yaourt bulgare brasse vanille"
    assert names["dessert"] == "Fruit"
    assert "bread" not in names
    assert tuesday.served


def test_kindergarten_menu_and_vegetarian() -> None:
    kindergarten = next(m for m in parse_rows(toulouse_rows(), "kindergarten") if m.day == date(2026, 12, 14))
    assert kindergarten.dishes["main"].name == "Pepites vegetales / Aiguillette de poulet citron"
    # A choice with meat is not vegetarian.
    assert kindergarten.dishes["main"].labels == []
    elementary = next(m for m in parse_rows(toulouse_rows(), "elementary") if m.day == date(2026, 12, 14))
    # A meatless dish code (PSV…) for every main course.
    assert elementary.dishes["main"].name == "Pois chiche aux legumes"
    assert elementary.dishes["main"].labels == ["vegetarian"]


def test_snacks_of_both_populations() -> None:
    wednesday = next(meal for meal in parse_rows(toulouse_rows(), "elementary") if meal.day == date(2026, 12, 16))
    assert "snack_kindergarten" in wednesday.dishes
    assert "snack_elementary" in wednesday.dishes
    assert "Gaillardise fraise" in wednesday.dishes["snack_elementary"].name


def test_portal_and_copy_agree() -> None:
    portal = parse_rows(toulouse_portal_rows(), "elementary")
    copy = parse_rows(toulouse_rows(), "elementary")
    assert [(m.day, {c: d.name for c, d in m.dishes.items()}) for m in portal] == [
        (m.day, {c: d.name for c, d in m.dishes.items()}) for m in copy
    ]


async def test_portal(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(TOULOUSE_PORTAL, json={"total_count": 82, "results": toulouse_portal_rows()})
    meals = await ToulouseCanteenApi(async_get_clientsession(hass)).async_meals("elementary", date(2026, 12, 15))
    assert [meal.day for meal in meals] == [date(2026, 12, 15), date(2026, 12, 16)]
    assert aioclient_mock.mock_calls[0][1].query["where"] == "datemenu>=date'2026-12-15'"


async def test_copy_when_portal_unreachable(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    rows = toulouse_rows()
    aioclient_mock.get(TOULOUSE_PORTAL, exc=TimeoutError())
    aioclient_mock.get(
        TOULOUSE_TABULAR,
        params={"page": "2"},
        json={"data": rows[50:], "links": {"next": None}},
    )
    aioclient_mock.get(
        TOULOUSE_TABULAR,
        json={"data": rows[:50], "links": {"next": f"{TOULOUSE_TABULAR}?page=2&page_size=100"}},
    )
    meals = await ToulouseCanteenApi(async_get_clientsession(hass)).async_meals("elementary", date(2026, 12, 14))
    assert len(meals) == 3
    assert meals[1].dishes["side"].name == "Frites au four"


async def test_followed_menu(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, toulouse_entry, freezer: FrozenDateTimeFactory
) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 12, 15, 9, 0, tzinfo=dt_util.get_default_time_zone()))
    aioclient_mock.get(TOULOUSE_PORTAL, json={"total_count": 82, "results": toulouse_portal_rows()})
    toulouse_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(toulouse_entry.entry_id)
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    today = hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, "toulouse_elementary_today"))
    assert today.state == "Pepites lingot sauce bolo / Blanquette de mouton"
    assert today.attributes["starter"] == "Rillettes de la mer / Pate gascon"
    nxt = hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, "toulouse_elementary_next"))
    assert nxt.attributes["date"] == "2026-12-16"
    (device,) = dr.async_entries_for_config_entry(dr.async_get(hass), toulouse_entry.entry_id)
    assert device.manufacturer == "Ville de Toulouse"
    # No school lookup for Toulouse: only the menus are read.
    assert all("toulouse" in str(call[1]) for call in aioclient_mock.mock_calls)
