"""Original MIT BeeAI MCP compatibility check; no model or provider credentials."""
import asyncio
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys

import socket_guard  # Install diagnostic before importing third-party packages.
from beeai_framework.tools import ToolError, ToolInputValidationError
from beeai_framework.tools.mcp import MCPTool
from beeai_framework.tools.types import RetryOptions, ToolRunOptions
from mcp import ClientSession, StdioServerParameters, stdio_client

checks = 0
AUDIT = Path("beeai-audit.json").resolve()
CONTAINER = f"sms-beeai-preview-{os.getpid()}"
OPTIONS = ToolRunOptions(retry_options=RetryOptions(max_retries=0), timeout=10)


def check(value, message):
    global checks
    assert value, message
    checks += 1


def calls():
    return json.loads(AUDIT.read_text())["tools"]


async def rejects(tool, args, expected):
    try:
        await tool.run(args, OPTIONS)
    except ToolError as error:
        check(isinstance(error, expected), "Expected concrete BeeAI tool error type")
        return error
    raise AssertionError("Expected tool rejection")


async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("stdio_proxy.py")), str(AUDIT), CONTAINER],
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools = {tool.name: tool for tool in await MCPTool.from_client(session)}
            check(set(tools) == {"search_operations", "inspect_operation", "preview_request", "execute_request"}, "Four real MCP tools")
            schema = tools["inspect_operation"].input_schema.model_json_schema()
            check("operation_id" in schema.get("required", []), "Operation identifier is required")
            found = await tools["search_operations"].run({"limit": 1}, OPTIONS)
            check(found.result["total"] == 197, "Dated operation catalog")
            check(found.result["request_sent"] is False, "Discovery sends no data request")
            inspected = await tools["inspect_operation"].run({"operation_id": "tiktok_profile"}, OPTIONS)
            check("handle" in inspected.result["input_schema"]["properties"], "Operation-specific schema retained")
            args = {"operation_id": "tiktok_profile", "parameters": {"handle": "synthetic_handle"}, "idempotency_key": "beeai-synthetic-001"}
            preview = await tools["preview_request"].run(args, OPTIONS)
            check(isinstance(preview.result, dict), "Smart parsing produces a dictionary")
            check(preview.result["request_sent"] is False, "Synthetic preview remains offline")
            check("estimated_unit_usd" in preview.result and bool(preview.result["price_version"]), "Dated cost metadata retained")
            check(json.loads(preview.get_text_content())["request_sent"] is False, "Text rendering preserves a JSON false value")
            before = len(calls())
            await rejects(tools["inspect_operation"], {}, ToolInputValidationError)
            check(len(calls()) == before, "Missing required tool input rejected before tools/call")
            before = len(calls())
            await rejects(tools["inspect_operation"], {"operation_id": "synthetic_unknown_operation"}, ToolError)
            check(len(calls()) == before + 1, "Server operation error is one call, no retry")
            before = len(calls())
            await rejects(tools["preview_request"], {**args, "parameters": {"handle": "synthetic_handle", "unknown_field": True}}, ToolError)
            check(len(calls()) == before + 1, "Operation parameter error reaches server exactly once")
            before = len(calls())
            error = await rejects(tools["execute_request"], {**args, "confirmed_unit_usd": preview.result["estimated_unit_usd"], "confirmed_price_version": preview.result["price_version"], "confirm_paid_request": True}, ToolError)
            check("disabled" in str(error).lower(), "Fixed container entrypoint refuses execution")
            check(len(calls()) == before + 1, "Refused execution not retried")
            raw_tools = {tool.name: tool for tool in await MCPTool.from_client(session, smart_parsing=False)}
            raw = await raw_tools["preview_request"].run(args, OPTIONS)
            check(isinstance(raw.result, list), "Disabling smart parsing keeps content blocks")
            check(json.loads(raw.result[0].text)["request_sent"] is False, "Raw content is still a synthetic offline plan")
            check(calls() == ["search_operations", "inspect_operation", "preview_request", "inspect_operation", "preview_request", "execute_request", "preview_request"], "Exactly seven MCP calls in expected order")
    remaining = subprocess.check_output(["docker", "ps", "-q", "--filter", f"name=^/{CONTAINER}$"], text=True).strip()
    check(not remaining, "Session and transport cleanup remove container")
    check(socket_guard.attempts == 0, "No external Python socket attempts")
    print(f"BEEAI_MCP_PREVIEW_OK checks={checks} toolsCalls={len(calls())} PythonSocketAttempts={socket_guard.attempts} providerKeys=0 paidCalls=0")
    print(f"TESTED_VERSIONS beeai-framework={version('beeai-framework')} mcp={version('mcp')} python={sys.version.split()[0]}")


if __name__ == "__main__":
    asyncio.run(main())
