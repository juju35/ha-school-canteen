"""Config flow (choice of the school) and options flow (snack)."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.school_canteen.const import CONF_CITY, CONF_KIND, CONF_SCHOOL_ID, CONF_SNACK, DOMAIN

from .conftest import SCHOOLS, SCHOOLS_URL, page


async def _start(hass: HomeAssistant, city: str = "rennes"):
    """Start the flow and pick the city."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["step_id"] == "user"
    return await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CITY: city})


async def test_pick_school(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(SCHOOLS_URL, json=page(SCHOOLS))
    result = await _start(hass)
    assert result["type"] is FlowResultType.FORM
    options = result["data_schema"].schema[CONF_SCHOOL_ID].config["options"]
    assert [option["label"] for option in options] == [
        "Ecole élémentaire Carle Bahon",
        "Ecole maternelle Carle Bahon",
        "Ecole primaire Miriam-Makeba",
    ]
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_SCHOOL_ID: "4752"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Ecole maternelle Carle Bahon"
    assert result["data"] == {
        "city": "rennes",
        "school_id": 4752,
        "school_name": "Ecole maternelle Carle Bahon",
        "sector": 2,
        "kind": "kindergarten",
    }
    assert result["result"].unique_id == "rennes_4752"


async def test_toulouse(hass: HomeAssistant) -> None:
    """Toulouse: no school list, the kindergarten or the elementary menu of the whole city."""
    result = await _start(hass, "toulouse")
    assert result["step_id"] == "toulouse"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_KIND: "elementary"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Toulouse – élémentaires"
    assert result["data"]["city"] == "toulouse"
    assert result["data"]["kind"] == "elementary"
    assert result["result"].unique_id == "toulouse_elementary"
    result = await _start(hass, "toulouse")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_KIND: "elementary"})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_followed_schools_hidden(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry) -> None:
    entry.add_to_hass(hass)
    aioclient_mock.get(SCHOOLS_URL, json=page(SCHOOLS))
    result = await _start(hass)
    labels = [o["label"] for o in result["data_schema"].schema[CONF_SCHOOL_ID].config["options"]]
    assert "Ecole maternelle Carle Bahon" not in labels


async def test_all_followed(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, entry) -> None:
    entry.add_to_hass(hass)
    aioclient_mock.get(SCHOOLS_URL, json=page([SCHOOLS[2]]))
    result = await _start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_cannot_connect(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(SCHOOLS_URL, status=500)
    result = await _start(hass)
    assert result["reason"] == "cannot_connect"


async def test_no_schools(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.get(SCHOOLS_URL, json=page([]))
    result = await _start(hass)
    assert result["reason"] == "no_schools"


async def test_options(hass: HomeAssistant, portal, entry) -> None:
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SNACK: "elementary"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SNACK: "elementary"}
