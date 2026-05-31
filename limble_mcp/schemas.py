"""Pydantic schemas for Limble CMMS MCP Server."""

from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field


class ListAssetsInput(BaseModel):
    """Input schema for listing assets."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=500, description="Maximum number of assets to return")] = 50


class GetAssetInput(BaseModel):
    """Input schema for getting a single asset."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="The unique identifier of the asset")]


class ListTasksInput(BaseModel):
    """Input schema for listing tasks (work orders, PMs, work requests)."""

    model_config = {"extra": "forbid"}

    task_type: Optional[
        Annotated[
            Literal["work_order", "pm", "work_request"],
            Field(description="Filter by task type: work_order, pm, or work_request"),
        ]
    ] = None
    status: Optional[Annotated[str, Field(description="Filter by task status")]] = None
    limit: Annotated[int, Field(ge=1, le=500, description="Maximum number of tasks to return")] = 50


class GetTaskInput(BaseModel):
    """Input schema for getting a single task."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="The unique identifier of the task")]


class CreateTaskInput(BaseModel):
    """Input schema for creating a new task (work order, PM, or work request)."""

    model_config = {"extra": "forbid"}

    title: Annotated[str, Field(min_length=1, max_length=500, description="Title of the task")]
    description: Optional[Annotated[str, Field(max_length=10000, description="Detailed description of the task")]] = None
    asset_id: Optional[Annotated[int, Field(gt=0, description="Associated asset ID")]] = None
    task_type: Annotated[
        Literal["work_order", "pm", "work_request"],
        Field(description="Type of task: work_order, pm, or work_request"),
    ]
    priority: Optional[
        Annotated[
            Literal["low", "medium", "high", "critical"],
            Field(description="Priority level of the task"),
        ]
    ] = None


class ListPartsInput(BaseModel):
    """Input schema for listing parts."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=500, description="Maximum number of parts to return")] = 50


class ListLocationsInput(BaseModel):
    """Input schema for listing locations."""

    model_config = {"extra": "forbid"}


class ListVendorsInput(BaseModel):
    """Input schema for listing vendors."""

    model_config = {"extra": "forbid"}
