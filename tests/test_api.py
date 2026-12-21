"""Parsing of the portal's records and paging of its answers."""

from __future__ import annotations

from datetime import date

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.api import (
    ApiError,
    RennesCanteenApi,
    parse_labels,
    parse_meal,
    parse_school,
)

from .conftest import EMPTY, MENUS_URL, SCHOOLS, SCHOOLS_URL, menu, page


@pytest.mark.parametrize(
    ("codes", "labels"),
    [
        ("UEL/ BIO", ["eu_dairy", "organic"]),
        ("BIO / UEF", ["organic", "eu_fruit_vegetable"]),
        ("AB", ["organic"]),
        ("BIO, AB", ["organic"]),
        ("VBF", ["french_meat"]),
        ("XYZ", ["xyz"]),
        ("", []),
        (None, []),
    ],
)
def test_labels(codes, labels) -> None:
    assert parse_labels(codes) == labels


def test_school_kind() -> None:
    assert parse_school(SCHOOLS[0]).kind == "elementary"
    assert parse_school(SCHOOLS[2]).kind == "kindergarten"
    assert parse_school({"organom": "Ecole maternelle Volga", "secteur": "3", "id_sitorg": "9"}).kind == "kindergarten"
    assert parse_school(SCHOOLS[3]) is None
    assert parse_school({"organom": " ", "secteur": 1, "id_sitorg": 2}) is None


def test_meal() -> None:
    meal = parse_meal(menu("2027-03-12", ouverture="Reprise", plat="  Rougail   saucisse "))
    assert meal.day == date(2027, 3, 12)
    assert meal.served
    assert meal.closed_reason is None
    assert meal.dishes["main"].name == "Rougail saucisse"
    assert meal.dishes["dairy"].labels == ["eu_dairy", "organic"]
    assert meal.dishes["snack_kindergarten"].labels == ["organic", "local"]
    assert meal.labels() == ["organic", "eu_dairy", "eu_fruit_vegetable"]
    assert meal.day_comment == "Reprise"


def test_closed_day() -> None:
    meal = parse_meal(menu("2027-03-16", ouverture="Férié", **EMPTY))
    assert not meal.served
    assert meal.closed_reason == "Férié"
    assert meal.labels() == []


def test_closed_word_in_every_course() -> None:
    """The portal puts "FERIE" in every course of a public holiday, with "VACANCES" as day comment."""
    fields = ("entree", "plat", "legumes", "laitage", "dessert", "gouter")
    record = menu("2026-12-25", ouverture="VACANCES", **dict.fromkeys(fields, "FERIE"), code_entree="FERIE")
    meal = parse_meal(record)
    assert not meal.served
    assert meal.closed_reason == "Férié"
    assert meal.dishes == {}
    assert meal.labels() == []


def test_sentence_in_every_course() -> None:
    """ "Repas de fin d'année" in every course and in the code fields: shown once, no labels."""
    text = "Repas de fin d'année"
    fields = ("entree", "plat", "legumes", "laitage", "dessert", "gouter")
    codes = ("code_entree", "code_plat", "code_legumes", "code_laitage", "code_dessert", "code_gouter")
    meal = parse_meal(
        menu("2026-12-17", ouverture=text, gouter_02=None, **dict.fromkeys(fields, text), **dict.fromkeys(codes, text))
    )
    assert meal.served
    assert list(meal.dishes) == ["main"]
    assert meal.dishes["main"].name == text
    assert meal.labels() == []


@pytest.mark.parametrize("codes", ["Repas de fin d'année", "FERIE", "Férié"])
def test_not_codes(codes) -> None:
    assert parse_labels(codes) == []


def test_bad_date() -> None:
    assert parse_meal({"plat": "x"}) is None
    assert parse_meal({"date": "soon"}) is None


async def test_pages(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """Every page is read until total_count is reached."""
    first = [menu(f"2027-01-{day:02d}") for day in range(1, 29)] * 4  # 112 records, 28 days
    aioclient_mock.get(MENUS_URL, params={"offset": "0"}, json={"total_count": 112, "results": first[:100]})
    aioclient_mock.get(MENUS_URL, params={"offset": "100"}, json={"total_count": 112, "results": first[100:]})
    meals = await RennesCanteenApi(async_get_clientsession(hass)).async_meals(2, date(2027, 1, 1))
    assert len(aioclient_mock.mock_calls) == 2
    assert [meal.day for meal in meals] == sorted({date(2027, 1, d) for d in range(1, 29)})
    query = aioclient_mock.mock_calls[0][1].query
    assert query["where"] == "secteur=2 and date>=date'2027-01-01'"
    assert query["order_by"] == "date"


async def test_schools(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(SCHOOLS_URL, json=page([*SCHOOLS, SCHOOLS[0]]))
    schools = await RennesCanteenApi(async_get_clientsession(hass)).async_schools()
    assert [school.id for school in schools] == [4751, 4752, 7138]


@pytest.mark.parametrize("answer", [{"status": 500}, {"json": {"error": "x"}}, {"exc": TimeoutError()}])
async def test_errors(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, answer) -> None:
    aioclient_mock.get(SCHOOLS_URL, **answer)
    with pytest.raises(ApiError):
        await RennesCanteenApi(async_get_clientsession(hass)).async_schools()


@pytest.mark.parametrize(
    ("notice", "reason"),
    [
        ("VACANCES", "Vacances"),
        ("Vacances de Noël", "Vacances"),
        ("Pont Ascension", "Pont de l’Ascension"),
        ("Jour férié (Noël)", "Férié"),
        ("Vacances scolaires", "Vacances"),
        ("Jour férié", "Férié"),
        ("FERIE", "Férié"),
        ("PONT", "Pont"),
        ("Pont de l'Ascension", "Pont de l’Ascension"),
    ],
)
def test_closure_overrides_populated_menu(notice: str, reason: str) -> None:
    """A closure in the daily notice takes precedence over ordinary dishes."""
    meal = parse_meal(menu("2026-12-21", ouverture=notice, plat="Chili sin carné"))
    assert meal is not None
    assert not meal.served
    assert meal.closed_reason == reason
    assert not meal.dishes
