"""Limble CMMS MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import LimbleClient, LimbleAPIError
from .schemas import (
    ListAssetsInput,
    GetAssetInput,
    ListTasksInput,
    GetTaskInput,
    CreateTaskInput,
    ListPartsInput,
    ListLocationsInput,
    ListVendorsInput,
)


APP_NAME = "limble-mcp"
server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("LIMBLE_ALLOW_WRITE", "false")
    if enabled.lower() != "true":
        return False, "write_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="list_assets", description="List all assets in the operator's Limble CMMS account. Standard read path for inventorying the equipment surface before scoping maintenance work.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"}}, "required": []}),
        Tool(name="get_asset", description="Get full metadata for a single asset by id, including parent location, maintenance history, and linked tasks.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="list_tasks", description="List tasks in Limble. Tasks include Work Orders, Preventive Maintenance, and Work Requests. Filter by task_type and status. Standard read path for triage.", inputSchema={"type": "object", "properties": {"task_type": {"type": "string", "description": "'work_order', 'pm', or 'work_request'"}, "status": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="get_task", description="Get full metadata for a single task by id, including title, description, asset, assignees, status, priority, due date.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="create_task", description="Create a new task on the operator's Limble account. Gated by LIMBLE_ALLOW_WRITE=true because every created task shows up in the operator's queue immediately. The MCP refuses unless the operator has explicitly authorized writes.", inputSchema={"type": "object", "properties": {"title": {"type": "string", "minLength": 1, "maxLength": 500}, "description": {"type": "string", "maxLength": 10000}, "asset_id": {"type": "integer", "minimum": 1}, "task_type": {"type": "string", "description": "'work_order', 'pm', or 'work_request'"}, "priority": {"type": "string"}}, "required": ["title", "task_type"]}),
        Tool(name="list_parts", description="Inventory the parts catalog with current stock levels. Used by an agent triaging a work order that needs replacement parts.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_locations", description="Inventory the location hierarchy in Limble. Used by an agent that needs to understand where assets live.", inputSchema={"type": "object", "properties": {}, "required": []}),
        Tool(name="list_vendors", description="Inventory vendors registered in Limble. Used by an agent triaging a work order that may need third-party service.", inputSchema={"type": "object", "properties": {}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = LimbleClient()
    try:
        if name == "list_assets":
            validated = ListAssetsInput(**arguments)
            result = await client.list_assets(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_asset":
            validated = GetAssetInput(**arguments)
            result = await client.get_asset(id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_tasks":
            validated = ListTasksInput(**arguments)
            result = await client.list_tasks(task_type=validated.task_type, status=validated.status, limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_task":
            validated = GetTaskInput(**arguments)
            result = await client.get_task(id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "create_task":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "LIMBLE_ALLOW_WRITE must be set to 'true' to enable task creation."}))]
            validated = CreateTaskInput(**arguments)
            result = await client.create_task(title=validated.title, description=validated.description, asset_id=validated.asset_id, task_type=validated.task_type, priority=validated.priority)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_parts":
            validated = ListPartsInput(**arguments)
            result = await client.list_parts(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_locations":
            _ = ListLocationsInput(**arguments)
            result = await client.list_locations()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_vendors":
            _ = ListVendorsInput(**arguments)
            result = await client.list_vendors()
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except LimbleAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "limble_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
