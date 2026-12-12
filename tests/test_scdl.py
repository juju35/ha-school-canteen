"""Towns publishing the national "menus collectifs" format: La Rochelle, and any town from its file's address."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import CONF_CITY, CONF_CSV_URL, CONF_SCHOOL_ID, CONF_SNACK, DOMAIN
from custom_components.school_canteen.scdl import (
    ScdlCanteenApi,
    find_csv_url,
    parse_kitchen,
    parse_kitchens,
    read_rows,
    school_name,
)

from .conftest import LA_ROCHELLE_CSV, LA_ROCHELLE_PAGE, la_rochelle_csv, la_rochelle_page

OTHER_CSV = "https://data.example.fr/menus-collectifs.csv"


def _other_town_csv() -> str:
    """Another town: semicolons, no restaurant id, eaters given by the restaurant type, plain diet text."""
    return (
        "menuCollNom;menuCollSiret;menuRestaurantNom;menuRestaurantType;menuRestaurantConvive;menuDate;"
        "menuRepasType;menuPlatType;menuPlatNom;menuPlatLabel;menuPlatRegime\n"
        "Commune de Exemple;21000000000000;Ecole des Lilas;élémentaire;;2026-12-17;déjeuner;entrée;Salade verte;bio;\n"
        "Commune de Exemple;21000000000000;Ecole des Lilas;élémentaire;;2026-12-17;déjeuner;plat principal;"
        "Omelette;;\n"
        "Commune de Exemple;21000000000000;Ecole des Lilas;élémentaire;;2026-12-17;déjeuner;plat principal;"
        "Omelette;;sans viande\n"
        "Commune de Exemple;21000000000000;Creche Soleil;crèche;;2026-12-17;déjeuner;plat principal;Purée;;\n"
    )


def test_school_name() -> None:
    assert school_name("1.2 BONGRAINE SCOLAIRE") == "Bongraine"
    assert school_name("1.5 VALIN/REY SCOLAIRE") == "Valin/Rey"
    assert school_name("3.5 LOUIS GUILLET MAT SCOLAIRE") == "Louis Guillet Maternelle"


def test_kitchens() -> None:
    kitchens = parse_kitchens(read_rows(la_rochelle_csv()))
    # Leisure centres are left out; a kitchen serving one kind of pupils is listed once.
    assert [(k.key, k.name, k.kind) for k in kitchens] == [
        ("29", "Bongraine", "kindergarten"),
        ("29", "Bongraine", "elementary"),
        ("19", "Louis Guillet Maternelle", "kindergarten"),
        ("15", "Raymond Bouchet", "kindergarten"),
        ("15", "Raymond Bouchet", "elementary"),
    ]
    assert kitchens[0].publisher == "Ville de La Rochelle"


def test_menu() -> None:
    meals = {meal.day: meal for meal in parse_kitchen(read_rows(la_rochelle_csv()), "15", "elementary")}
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
    friday = next(m for m in parse_kitchen(read_rows(la_rochelle_csv()), "15", "kindergarten") if m.day.day == 18)
    # No main course that day: the side dish is the main one, the same in the meatless menu.
    assert friday.dishes["main"].name == "Gratin de macaronis aux légumes"
    assert friday.dishes["main"].labels == ["organic", "vegetarian"]
    assert "side" not in friday.dishes
    # The chocolate given that day ("autre") is not a course.
    assert "Chocolat" not in [dish.name for dish in friday.dishes.values()]


def test_other_town_file() -> None:
    rows = read_rows(_other_town_csv())
    (kitchen,) = parse_kitchens(rows)
    assert (kitchen.key, kitchen.name, kitchen.kind, kitchen.publisher) == (
        "Ecole des Lilas",
        "Ecole Des Lilas",
        "elementary",
        "Commune de Exemple",
    )
    (meal,) = parse_kitchen(rows, kitchen.key, "elementary")
    assert meal.dishes["main"].name == "Omelette"
    assert meal.dishes["main"].labels == ["vegetarian"]
    assert meal.dishes["starter"].labels == ["organic"]


def test_find_csv_url() -> None:
    assert find_csv_url(la_rochelle_page()) == LA_ROCHELLE_CSV
    assert find_csv_url('<a href="https://x.fr/new/menus_collectifs.csv">') == "https://x.fr/new/menus_collectifs.csv"
    assert find_csv_url("<html></html>") is None


async def test_file_moved(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """La Rochelle's file is gone: its new address is read on the dataset page."""
    moved = "https://opendata.agglo-larochelle.fr/sites/default/files/dataset/new/menus_collectifs.csv"
    aioclient_mock.get(LA_ROCHELLE_CSV, status=404)
    aioclient_mock.get(LA_ROCHELLE_PAGE, text=la_rochelle_page().replace(LA_ROCHELLE_CSV, moved))
    aioclient_mock.get(moved, text=la_rochelle_csv())
    api = ScdlCanteenApi(async_get_clientsession(hass), LA_ROCHELLE_CSV, LA_ROCHELLE_PAGE)
    meals = await api.async_meals("15", "elementary", date(2026, 12, 18))
    assert [meal.day for meal in meals] == [date(2026, 12, 18)]
    assert api.csv_url == moved


async def test_config_flow_la_rochelle(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: "la_rochelle"})
    assert result["step_id"] == "kitchen"
    assert result["description_placeholders"] == {"town": "Ville de La Rochelle"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_SCHOOL_ID: "la_rochelle_15_elementary"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Raymond Bouchet – élémentaire"
    assert result["data"] == {
        "city": "la_rochelle",
        "school_id": 15,
        "restaurant": "15",
        "school_name": "Raymond Bouchet – élémentaire",
        "sector": 0,
        "kind": "elementary",
        "publisher": "Ville de La Rochelle",
    }
    assert result["result"].unique_id == "la_rochelle_15_elementary"


async def test_config_flow_unreachable(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(LA_ROCHELLE_CSV, status=503)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: "la_rochelle"})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_config_flow_other_town(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get("https://data.example.fr/not-a-menu.csv", text="a,b\n1,2\n")
    aioclient_mock.get(OTHER_CSV, text=_other_town_csv())
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: "other"})
    assert result["step_id"] == "other"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CSV_URL: "https://data.example.fr/not-a-menu.csv"}
    )
    assert result["errors"] == {"base": "invalid_file"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CSV_URL: OTHER_CSV})
    assert result["step_id"] == "kitchen"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_SCHOOL_ID: "other_21000000000000_ecole_des_lilas_elementary"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Ecole Des Lilas – élémentaire"
    assert result["data"]["csv_url"] == OTHER_CSV
    assert result["data"]["restaurant"] == "Ecole des Lilas"
    assert result["data"]["school_id"] == 0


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


async def test_repair_issue_after_a_day(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, la_rochelle_entry, freezer: FrozenDateTimeFactory
) -> None:
    """A source down for a day raises a repair issue, removed once the menus are read again."""
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    la_rochelle_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(la_rochelle_entry.entry_id)
    await hass.async_block_till_done()
    coordinator = la_rochelle_entry.runtime_data
    issues = ir.async_get(hass)

    aioclient_mock.clear_requests()
    aioclient_mock.get(LA_ROCHELLE_CSV, status=503)
    await coordinator.async_refresh()
    assert issues.async_get_issue(DOMAIN, coordinator.issue_id) is None
    freezer.tick(timedelta(hours=25))
    await coordinator.async_refresh()
    issue = issues.async_get_issue(DOMAIN, coordinator.issue_id)
    assert issue is not None
    assert issue.translation_placeholders["publisher"] == "Ville de La Rochelle"

    aioclient_mock.clear_requests()
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    await coordinator.async_refresh()
    assert issues.async_get_issue(DOMAIN, coordinator.issue_id) is None


async def test_options_file_address(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, la_rochelle_entry: MockConfigEntry
) -> None:
    """The file address set in the options is read from then on (the entry reloads)."""
    moved = "https://example.org/menus_collectifs.csv"
    aioclient_mock.get(LA_ROCHELLE_CSV, text=la_rochelle_csv())
    aioclient_mock.get(moved, text=la_rochelle_csv())
    la_rochelle_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(la_rochelle_entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(la_rochelle_entry.entry_id)
    assert CONF_CSV_URL in result["data_schema"].schema
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SNACK: "auto", CONF_CSV_URL: "ftp://nope"}
    )
    assert result["errors"] == {CONF_CSV_URL: "invalid_url"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SNACK: "auto", CONF_CSV_URL: moved}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert la_rochelle_entry.runtime_data.csv_url == moved
