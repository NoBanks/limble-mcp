"""Smoke tests for limble-mcp."""

import os
from unittest.mock import patch

import pytest

from limble_mcp.schemas import (
    ListAssetsInput,
    GetAssetInput,
    ListTasksInput,
    GetTaskInput,
    CreateTaskInput,
    ListPartsInput,
    ListLocationsInput,
    ListVendorsInput,
)
from limble_mcp.server import _check_write_enabled, list_tools
from limble_mcp.client import LimbleClient, LimbleAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("LIMBLE_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"list_assets", "get_asset", "list_tasks", "get_task", "create_task", "list_parts", "list_locations", "list_vendors"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 20


def test_list_assets_default():
    assert ListAssetsInput().limit == 50


def test_get_asset_valid():
    assert GetAssetInput(id=42).id == 42


def test_get_asset_rejects_zero():
    with pytest.raises(Exception):
        GetAssetInput(id=0)


def test_list_tasks_defaults():
    inp = ListTasksInput()
    assert inp.task_type is None and inp.status is None and inp.limit == 50


def test_list_tasks_filters():
    inp = ListTasksInput(task_type="work_order", status="open", limit=100)
    assert inp.task_type == "work_order"
    assert inp.limit == 100


def test_get_task_valid():
    assert GetTaskInput(id=99).id == 99


def test_create_task_minimal():
    inp = CreateTaskInput(title="Replace bearing", task_type="work_order")
    assert inp.title == "Replace bearing"
    assert inp.task_type == "work_order"
    assert inp.description is None


def test_create_task_full():
    inp = CreateTaskInput(title="Quarterly HVAC PM", description="check filters", asset_id=12, task_type="pm", priority="high")
    assert inp.priority == "high"


def test_create_task_rejects_empty_title():
    with pytest.raises(Exception):
        CreateTaskInput(title="", task_type="work_order")


def test_list_parts_default():
    assert ListPartsInput().limit == 50


def test_list_locations_empty():
    assert ListLocationsInput() is not None


def test_list_vendors_empty():
    assert ListVendorsInput() is not None


def test_write_gate_disabled_default():
    enabled, err = _check_write_enabled()
    assert enabled is False
    assert err == "write_disabled"


def test_write_gate_enables_with_env():
    with patch.dict(os.environ, {"LIMBLE_ALLOW_WRITE": "true"}):
        enabled, err = _check_write_enabled()
        assert enabled is True
        assert err is None


def test_client_raises_if_api_key_missing():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError):
            LimbleClient()


def test_client_uses_default_base_url():
    with patch.dict(os.environ, {"LIMBLE_API_KEY": "test-key"}, clear=True):
        client = LimbleClient()
        assert "api.limblecmms.com" in str(client._client.base_url)


def test_client_honors_regional_base_url():
    with patch.dict(os.environ, {"LIMBLE_API_KEY": "test-key", "LIMBLE_API_BASE": "https://eu-api.limblecmms.com"}, clear=True):
        client = LimbleClient()
        assert "eu-api.limblecmms.com" in str(client._client.base_url)


def test_limble_api_error_carries_status_code():
    err = LimbleAPIError(status_code=403, message="forbidden")
    assert err.status_code == 403
    assert err.message == "forbidden"
