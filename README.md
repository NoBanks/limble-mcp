markdown
# limble-mcp

MCP server for Limble CMMS API V2, the asset-heavy CMMS for manufacturing, facilities, fleet, and energy.

## Overview

This MCP server provides AI agents with 8 tools to manage assets, tasks (work orders + PM + work requests), parts, locations, and vendors across a Limble CMMS deployment.

## Features

- **8 tools** for asset and work-order management
- **Regional endpoint support** for non-US accounts (Canada, Australia, Europe, 21 CFR)
- **Async httpx client** with 60s timeout
- **Pydantic v2 schemas** for type-safe inputs
- **Env-gated writes** via `LIMBLE_ALLOW_WRITE`

## Installation
