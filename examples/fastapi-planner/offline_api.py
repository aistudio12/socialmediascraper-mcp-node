"""MIT. Local planning-only FastAPI facade for SocialMediaScraper's real MCP.

Official service: https://socialmediascraper.org/
This example exposes no paid execution route and accepts no provider key.
"""
from __future__ import annotations
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta
import json
import os
from pathlib import Path as FilePath
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, JsonValue
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PLANNING_TOOLS = {'search_operations', 'inspect_operation', 'preview_request'}

class PreviewBody(BaseModel):
    model_config = ConfigDict(extra='forbid')
    operation_id: str = Field(min_length=1, max_length=100)
    parameters: dict[str, JsonValue] = Field(default_factory=dict, max_length=30)
    idempotency_key: str = Field(default='fastapi-synthetic-offline', min_length=1, max_length=128)

async def get_session(request: Request) -> AsyncIterator[ClientSession]:
    state = request.app.state
    state.in_flight += 1
    state.max_in_flight = max(state.max_in_flight, state.in_flight)
    try:
        yield state.session
    finally:
        state.in_flight -= 1

# A shared, yielding dependency holds one slot until request cleanup finishes.
SessionDep = Annotated[ClientSession, Depends(get_session, max_concurrency=1)]

async def call_planning(session: ClientSession, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name not in PLANNING_TOOLS:
        raise RuntimeError('Only fixed planning tool names may be routed')
    result = await session.call_tool(name, arguments)
    if isinstance(result.structuredContent, dict):
        data = result.structuredContent
    else:
        texts = [x.text for x in result.content if x.type == 'text']
        if len(texts) != 1:
            raise RuntimeError('Expected exactly one JSON text content')
        data = json.loads(texts[0])
    if not isinstance(data, dict):
        raise RuntimeError('Expected JSON object from planning tool')
    if result.isError:
        raise HTTPException(status_code=422, detail={'code': 'mcp_input_error', 'message': str(data.get('error', 'Invalid planning input'))[:512]})
    return data

def create_app(node: str, cli: FilePath, guard: FilePath | None = None) -> FastAPI:
    args = [str(cli.resolve(strict=True))]
    if guard:
        args = ['--import', str(guard.resolve(strict=True)), *args]
    params = StdioServerParameters(command=node, args=args, env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
        'SOCIALMEDIASCRAPER_API_KEY': '',
    })
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.sessions_started += 1
        try:
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    app.state.advertised_tools = sorted(x.name for x in tools.tools)
                    if app.state.advertised_tools != ['execute_request','inspect_operation','preview_request','search_operations']:
                        raise RuntimeError('Unexpected MCP server contract')
                    app.state.session = session
                    yield
        finally:
            app.state.session = None
            app.state.sessions_closed += 1

    app = FastAPI(
        title='SocialMediaScraper offline request planning example',
        version='0.1.0', lifespan=lifespan, max_body_size=32768,
        description='[Official website: socialmediascraper.org](https://socialmediascraper.org/) — Local example, not a deployed provider API. Free previews do not include free data execution.',
        openapi_external_docs={'description':'Official API documentation','url':'https://socialmediascraper.org/docs/'},
        redoc_url=None,
    )
    app.state.sessions_started = app.state.sessions_closed = 0
    app.state.in_flight = app.state.max_in_flight = 0
    app.state.session = None

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Omit raw input values from this validation response; not a general secret scrubber.
        details = [{'loc': list(x['loc']), 'type': x['type'], 'message': x['msg']} for x in exc.errors()]
        return JSONResponse(status_code=422, content={'detail': {'code': 'http_input_error', 'errors': details}})

    @app.get('/operations', tags=['Offline planning'])
    async def operations(session: SessionDep, limit: Annotated[int, Query(ge=1, le=25)] = 10) -> dict[str, Any]:
        return await call_planning(session, 'search_operations', {'limit': limit})

    @app.get('/operations/{operation_id}', tags=['Offline planning'])
    async def operation_schema(session: SessionDep, operation_id: Annotated[str, Path(min_length=1, max_length=100)]) -> dict[str, Any]:
        return await call_planning(session, 'inspect_operation', {'operation_id': operation_id})

    @app.post('/preview', tags=['Offline planning'])
    async def preview(body: PreviewBody, session: SessionDep) -> dict[str, Any]:
        return await call_planning(session, 'preview_request', body.model_dump())

    return app

def from_environment() -> FastAPI:
    """Uvicorn factory; reads only this example's explicit launcher settings."""
    guard = os.environ.get('MCP_GUARD_PATH')
    return create_app(os.environ.get('MCP_NODE_EXECUTABLE', 'node'), FilePath(os.environ['MCP_CLI_PATH']), FilePath(guard) if guard else None)
