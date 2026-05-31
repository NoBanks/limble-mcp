"""Limble CMMS API V2 client."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://api.limblecmms.com"


class LimbleAPIError(Exception):
    """Raised when the Limble API returns an error."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"Limble API error ({status_code}): {message}")


class LimbleClient:
    """Async client for the Limble CMMS API V2."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        """Initialize the Limble client.

        Args:
            api_key: Limble API token. Falls back to LIMBLE_API_KEY env var.
            base_url: API base URL. Falls back to LIMBLE_API_BASE env var,
                then DEFAULT_BASE_URL.
            timeout: Request timeout in seconds. Defaults to 60.
        """
        self._api_key = api_key or os.environ.get("LIMBLE_API_KEY", "")
        if not self._api_key:
            raise ValueError("api_key is required (or set LIMBLE_API_KEY env var)")

        self._base_url = (base_url or os.environ.get("LIMBLE_API_BASE") or DEFAULT_BASE_URL).rstrip("/")

        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(timeout),
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        """Make an HTTP request to the Limble API.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path (e.g. "/assets").
            **kwargs: Additional arguments passed to httpx request.

        Returns:
            Parsed JSON response.

        Raises:
            LimbleAPIError: If the API returns an error status code.
        """
        response = await self._client.request(method, path, **kwargs)
        if not response.is_success:
            try:
                error_body = response.json()
                error_message = error_body.get("message", response.text)
            except Exception:
                error_message = response.text
            raise LimbleAPIError(status_code=response.status_code, message=error_message)
        if response.text:
            return response.json()
        return None

    async def list_assets(self, limit: int = 50) -> Any:
        """List assets.

        Args:
            limit: Maximum number of assets to return.

        Returns:
            List of assets.
        """
        return await self._request("GET", "/assets", params={"limit": limit})

    async def get_asset(self, asset_id: int) -> Any:
        """Get a single asset by ID.

        Args:
            asset_id: The asset ID.

        Returns:
            Asset details.
        """
        return await self._request("GET", f"/assets/{asset_id}")

    async def list_tasks(
        self,
        task_type: str | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> Any:
        """List tasks (work orders, PMs, work requests).

        Args:
            task_type: Filter by task type ('work_order', 'pm', 'work_request').
            status: Filter by status.
            limit: Maximum number of tasks to return.

        Returns:
            List of tasks.
        """
        params: dict[str, Any] = {"limit": limit}
        if task_type:
            params["taskType"] = task_type
        if status:
            params["status"] = status
        return await self._request("GET", "/tasks", params=params)

    async def get_task(self, task_id: int) -> Any:
        """Get a single task by ID.

        Args:
            task_id: The task ID.

        Returns:
            Task details.
        """
        return await self._request("GET", f"/tasks/{task_id}")

    async def create_task(
        self,
        title: str,
        task_type: str,
        description: str | None = None,
        asset_id: int | None = None,
        priority: str | None = None,
    ) -> Any:
        """Create a new task.

        Args:
            title: Task title.
            task_type: Task type ('work_order', 'pm', 'work_request').
            description: Task description.
            asset_id: Associated asset ID.
            priority: Task priority.

        Returns:
            Created task details.
        """
        payload: dict[str, Any] = {"title": title, "taskType": task_type}
        if description:
            payload["description"] = description
        if asset_id:
            payload["assetId"] = asset_id
        if priority:
            payload["priority"] = priority
        return await self._request("POST", "/tasks", json=payload)

    async def list_parts(self, limit: int = 50) -> Any:
        """List parts.

        Args:
            limit: Maximum number of parts to return.

        Returns:
            List of parts.
        """
        return await self._request("GET", "/parts", params={"limit": limit})

    async def list_locations(self) -> Any:
        """List locations.

        Returns:
            List of locations.
        """
        return await self._request("GET", "/locations")

    async def list_vendors(self) -> Any:
        """List vendors.

        Returns:
            List of vendors.
        """
        return await self._request("GET", "/vendors")
