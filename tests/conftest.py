"""Fixtures: answers of the Rennes Métropole open data portal, shaped like the real records."""

from __future__ import annotations

import json
from pathlib import Path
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


TOULOUSE_PORTAL = "https://data.toulouse-metropole.fr/api/explore/v2.1/catalog/datasets/menus/records"
TOULOUSE_TABULAR = "https://tabular-api.data.gouv.fr/api/resources/41885e64-c5b0-4fbe-83a3-d27f39dde1ad/data/"


def toulouse_rows() -> list[dict[str, Any]]:
    """Rows of 14-16 December 2026, as the data.gouv.fr copy names its columns (capitalised)."""
    return json.loads((Path(__file__).parent / "fixtures" / "toulouse_menus.json").read_text(encoding="utf-8"))


def toulouse_portal_rows() -> list[dict[str, Any]]:
    """The same rows as the city's portal returns them (lower-case columns, UTC midnight dates)."""
    return [
        {**{key.lower(): value for key, value in row.items()}, "datemenu": row["DateMenu"][:10] + "T00:00:00+00:00"}
        for row in toulouse_rows()
    ]


@pytest.fixture
def toulouse_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Toulouse – élémentaires",
        unique_id="toulouse_elementary",
        data={
            "city": "toulouse",
            CONF_SCHOOL_ID: 0,
            CONF_SCHOOL_NAME: "Toulouse – élémentaires",
            CONF_SECTOR: 0,
            CONF_KIND: "elementary",
        },
    )


LA_ROCHELLE_CSV = (
    "https://opendata.agglo-larochelle.fr/sites/default/files/dataset/792/b913c-e098-4215-b4d5-d987f8b50e85/"
    "menus_collectifs.csv"
)


def la_rochelle_csv() -> str:
    """Rows of 17-18 December 2026 of three school kitchens and a leisure centre, as published."""
    return (Path(__file__).parent / "fixtures" / "larochelle_menus.csv").read_text(encoding="utf-8")


LA_ROCHELLE_PAGE = (
    "https://opendata.agglo-larochelle.fr/visualisation/information/?id=792b913c-e098-4215-b4d5-d987f8b50e85"
)


def la_rochelle_page() -> str:
    """The dataset page, reduced to the dataset description carrying the file's versions."""
    return (Path(__file__).parent / "fixtures" / "larochelle_page.html").read_text(encoding="utf-8")


@pytest.fixture
def la_rochelle_entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Raymond Bouchet – élémentaire",
        unique_id="la_rochelle_15_elementary",
        data={
            "city": "la_rochelle",
            CONF_SCHOOL_ID: 15,
            "restaurant": "15",
            "publisher": "Ville de La Rochelle",
            CONF_SCHOOL_NAME: "Raymond Bouchet – élémentaire",
            CONF_SECTOR: 0,
            CONF_KIND: "elementary",
        },
    )
