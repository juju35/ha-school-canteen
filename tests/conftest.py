"""Fixtures: answers of the Rennes Métropole open data portal, shaped like the real records."""

from __future__ import annotations

from typing import Any

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import (
    API_BASE,
    CONF_KIND,
    CONF_SCHOOL_ID,
    CONF_SCHOOL_NAME,
    CONF_SECTOR,
    DATASET_MENUS,
    DATASET_SCHOOLS,
    DOMAIN,
)

SCHOOLS_URL = f"{API_BASE}/{DATASET_SCHOOLS}/records"
MENUS_URL = f"{API_BASE}/{DATASET_MENUS}/records"

SCHOOLS: list[dict[str, Any]] = [
    {
        "organom": "Ecole primaire Miriam-Makeba",
        "secteur": 1,
        "id_sitorg": 7138,
        "nom_specialite_principale": "Ecole élémentaire",
    },
    {
        "organom": "Ecole élémentaire Carle Bahon",
        "secteur": 2,
        "id_sitorg": 4751,
        "nom_specialite_principale": "Ecole élémentaire",
    },
    {
        "organom": "Ecole maternelle Carle Bahon",
        "secteur": 2,
        "id_sitorg": 4752,
        "nom_specialite_principale": "Ecole maternelle",
    },
    # Incomplete records are skipped.
    {"organom": "Ecole sans secteur", "secteur": None, "id_sitorg": 1},
]

KINDERGARTEN = SCHOOLS[2]


def menu(day: str, **values: Any) -> dict[str, Any]:
    """A record of menus-cantines for sector 2; every course filled unless overridden."""
    record = {
        "date": day,
        "secteur": 2,
        "type": None,
        "ouverture": None,
        "code_entree": "BIO",
        "entree": "Carotte râpées miel",
        "code_plat": "BIO",
        "plat": "Rougail saucisse",
        "code_legumes": "BIO",
        "legumes": "Riz",
        "code_laitage": "UEL/ BIO",
        "laitage": "Yaourt aux fruits",
        "code_dessert": "BIO / UEF",
        "dessert": "Fruit de saison",
        "code_gouter": "BIO / LOC",
        "gouter": "Pain / Beurre Corbeille de fruits Lait ou fromage",
        "code_gouter_02": "BIO / LOC",
        "gouter_02": "Pain Fagot et Froment Clémentines",
    }
    record.update(values)
    return record


EMPTY = dict.fromkeys(
    (
        "code_entree",
        "entree",
        "code_plat",
        "plat",
        "code_legumes",
        "legumes",
        "code_laitage",
        "laitage",
        "code_dessert",
        "dessert",
        "code_gouter",
        "gouter",
        "code_gouter_02",
        "gouter_02",
    )
)

MENUS: list[dict[str, Any]] = [
    menu("2027-03-12", ouverture="Reprise"),
    menu("2027-03-15", code_plat="VEGE / BIO", plat="Boulettes de lentilles", code_legumes=None),
    menu("2027-03-16", ouverture="Férié", **EMPTY),
    menu("2027-03-17", plat="Poisson pané", code_plat="DUR"),
]


def page(results: list[dict[str, Any]]) -> dict[str, Any]:
    return {"total_count": len(results), "results": results}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    yield


@pytest.fixture
def portal(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """The portal answering for the kindergarten (school lookup by id) and the menus of sector 2."""
    aioclient_mock.get(SCHOOLS_URL, params={"where": "id_sitorg=4752"}, json=page([KINDERGARTEN]))
    aioclient_mock.get(SCHOOLS_URL, json=page(SCHOOLS))
    aioclient_mock.get(MENUS_URL, json=page(MENUS))
    return aioclient_mock


@pytest.fixture
def entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Ecole maternelle Carle Bahon",
        unique_id="rennes_4752",
        data={
            CONF_SCHOOL_ID: 4752,
            CONF_SCHOOL_NAME: "Ecole maternelle Carle Bahon",
            CONF_SECTOR: 2,
            CONF_KIND: "kindergarten",
        },
    )
