"""MIT. Async Strawberry queries over a fixed, offline stdio MCP adapter."""
from __future__ import annotations
import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncIterator

import strawberry
from strawberry.scalars import JSON
from strawberry.types import Info
from graphql import GraphQLError
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@strawberry.type
class PlanningResult:
    ok: bool
    tool: str
    provider_data_request_sent: bool
    data: JSON


class PlanningContext:
    """One initialized connection, serialized even for parallel GraphQL fields."""

    def __init__(self, session: ClientSession) -> None:
        self.session = session
        self.lock = asyncio.Lock()
        self.calls: list[str] = []
        self.active_calls = 0
        self.max_active_calls = 0

    async def call(self, name: str, arguments: dict[str, Any]) -> PlanningResult:
        if name not in {"search_operations", "inspect_operation", "preview_request"}:
            raise ValueError("Unsupported planning tool")
        async with self.lock:
            self.active_calls += 1
            self.max_active_calls = max(self.max_active_calls, self.active_calls)
            self.calls.append(name)
            try:
                wire = (await self.session.call_tool(name, arguments)).model_dump(
                    mode="json", by_alias=True
                )
            finally:
                self.active_calls -= 1
        data = wire.get("structuredContent", wire.get("structured_content"))
        if not isinstance(data, dict):
            chunks = [x["text"] for x in wire.get("content", []) if x.get("type") == "text"]
            if len(chunks) != 1:
                raise ValueError("Expected one local MCP result")
            data = json.loads(chunks[0])
        return PlanningResult(
            ok=not bool(wire.get("isError") or wire.get("is_error")),
            tool=name,
            provider_data_request_sent=False,
            data=data,
        )


@asynccontextmanager
async def planning_context(
    node: Path, cli: Path, guard: Path | None = None
) -> AsyncIterator[PlanningContext]:
    args = [str(cli.resolve(strict=True))]
    if guard is not None:
        args = ["--import", str(guard.resolve(strict=True)), *args]
    parameters = StdioServerParameters(
        command=str(node.resolve(strict=True)), args=args,
        env={
            "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
            "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0",
            "SOCIALMEDIASCRAPER_API_KEY": "",
        },
    )
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = sorted(t.name for t in (await session.list_tools()).tools)
            if tools != ["execute_request", "inspect_operation", "preview_request", "search_operations"]:
                raise RuntimeError("Unexpected fixed local MCP contract")
            yield PlanningContext(session)


def validate_operation(value: str) -> None:
    if not 1 <= len(value) <= 100:
        raise GraphQLError("Operation ID must contain 1–100 characters")


@strawberry.type
class Query:
    @strawberry.field
    async def catalog(self, info: Info[PlanningContext, None], query: str = "", limit: int = 5) -> PlanningResult:
        if not 1 <= limit <= 25 or len(query) > 200:
            raise GraphQLError("Use limit 1–25 and query up to 200 characters")
        return await info.context.call("search_operations", {"query": query, "limit": limit})

    @strawberry.field
    async def operation(self, info: Info[PlanningContext, None], operation_id: str) -> PlanningResult:
        validate_operation(operation_id)
        return await info.context.call("inspect_operation", {"operation_id": operation_id})

    @strawberry.field
    async def preview(self, info: Info[PlanningContext, None], operation_id: str, parameters: JSON) -> PlanningResult:
        validate_operation(operation_id)
        try:
            encoded = json.dumps(parameters, allow_nan=False).encode()
        except (TypeError, ValueError):
            raise GraphQLError("Parameters must be a finite JSON object") from None
        if not isinstance(parameters, dict) or len(encoded) > 65536:
            raise GraphQLError("Parameters must be a JSON object up to 64KiB")
        return await info.context.call("preview_request", {
            "operation_id": operation_id, "parameters": parameters,
            "idempotency_key": "strawberry-synthetic-preview-001",
        })


# No mutations, subscriptions or paid execution field. This is not a public server.
schema = strawberry.Schema(query=Query)
