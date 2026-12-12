"""La Rochelle: the school kitchens, their menus in the national format, and a followed kitchen."""

from __future__ import annotations

from datetime import date, datetime

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import CONF_CITY, CONF_SCHOOL_ID, DOMAIN
from custom_components.school_canteen.larochelle import (
    LaRochelleCanteenApi,
    parse_kitchen,
    parse_schools,
    read_rows,
    school_name,
)

from .conftest import LA_ROCHELLE_CSV, la_rochelle_csv


def test_school_name() -> None:
    assert school_name("1.2 BONGRAINE SCOLAIRE") == "Bongraine"
    assert school_name("1.5 VALIN/REY SCOLAIRE") == "Valin/Rey"
    assert school_name("3.5 LOUIS GUILLET MAT SCOLAIRE") == "Louis Guillet Maternelle"


def test_schools() -> None:
    schools = parse_schools(read_rows(la_rochelle_csv()))
    # Leisure centres are left out; a kitchen serving one kind of pupils is listed once.
    assert [(s.id, s.name, s.kind) for s in schools] == [
        (29, "Bongraine", "kindergarten"),
        (29, "Bongraine", "elementary"),
        (19, "Louis Guillet Maternelle", "kindergarten"),
        (15, "Raymond Bouchet", "kindergarten"),
        (15, "Raymond Bouchet", "elementary"),
    ]


def test_menu() -> None:
    meals = {meal.day: meal for meal in parse_kitchen(read_rows(la_rochelle_csv()), 15, "elementary")}
    assert sorted(meals) == [date(2026, 12, 17), date(2026, 12, 18)]
    thursday = meals[date(2026, 12, 17)]
    # Two starters: a choice. The meatless menu (Flan de carottes) is not the standard main course.
    assert thursday.dishes["starter"].name == "Blinis au saumon et fromage frais et salade / Cocktail de fruits"
    assert thursday.dishes["main"].name == "Rôti de boeuf sauce aux airelles"
    assert thursday.dishes["main"].labels == ["french_meat", "sustainable"]
    assert thursday.dishes["side"].name == "Pomme duchesse"
    assert thursday.dishes["snack_elementary"].name == "Barre de chocolat noir, Baguette"
    assert thursday.served


def test_meatless_day() -> None:
    friday = next(m for m in parse_kitchen(read_rows(la_rochelle_csv()), 15, "kindergarten") if m.day.day == 18)
    # No main course that day: the side dish is the main one, the same in the meatless menu.
    assert friday.dishes["main"].name == "Gratin de macaronis aux légumes"
    assert friday.dishes["main"].labels == ["organic", "vegetarian"]
    assert "side" not in friday.dishes
    # The chocolate given that day ("autre") is not a course.
    assert "Chocolat" not in [dish.name for dish in friday.dishes.values()]


async def test_api(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    api = LaRochelleCanteenApi(async_get_clientsession(hass))
    schools = await api.async_schools()
    meals = await api.async_meals(schools[0], date(2026, 12, 18))
    assert [meal.day for meal in meals] == [date(2026, 12, 18)]


async def test_config_flow(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: "la_rochelle"})
    assert result["step_id"] == "la_rochelle"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_SCHOOL_ID: "la_rochelle_15_elementary"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Raymond Bouchet – élémentaire"
    assert result["data"] == {
        "city": "la_rochelle",
        "school_id": 15,
        "school_name": "Raymond Bouchet – élémentaire",
        "sector": 0,
        "kind": "elementary",
    }
    assert result["result"].unique_id == "la_rochelle_15_elementary"


async def test_config_flow_unreachable(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(LA_ROCHELLE_CSV, status=503)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: "la_rochelle"})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_followed_kitchen(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, la_rochelle_entry, freezer: FrozenDateTimeFactory
) -> None:
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(datetime(2026, 12, 17, 9, 0, tzinfo=dt_util.get_default_time_zone()))
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    la_rochelle_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(la_rochelle_entry.entry_id)
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    today = hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, "la_rochelle_15_elementary_today"))
    assert today.state == "Rôti de boeuf sauce aux airelles"
    nxt = hass.states.get(registry.async_get_entity_id("sensor", DOMAIN, "la_rochelle_15_elementary_next"))
    assert nxt.state == "Gratin de macaronis aux légumes"
    assert nxt.attributes["vegetarian"] is True
    (device,) = dr.async_entries_for_config_entry(dr.async_get(hass), la_rochelle_entry.entry_id)
    assert device.manufacturer == "Ville de La Rochelle"
