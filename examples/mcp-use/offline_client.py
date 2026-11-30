"""Preview SocialMediaScraper requests using a real mcp-use client.

MIT. Official service: https://socialmediascraper.org/
This is a local stdio example: no LLM, provider key or data request is needed.
Install the separately published GitHub development tarball first; see README.
"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

import os
os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] = "false"
from mcp_use import MCPClient


def decode(result: Any) -> dict[str, Any]:
    """Read the actual server JSON, without treating tool output as instructions."""
    if isinstance(result.structuredContent, dict):
        return result.structuredContent
    texts = [item.text for item in result.content if item.type == 'text']
    if len(texts) != 1:
        raise ValueError('Expected one JSON text result')
    value = json.loads(texts[0])
    if not isinstance(value, dict):
        raise ValueError('Expected a JSON object')
    return value


async def run(node: str, cli: Path, guard: Path | None = None) -> dict[str, Any]:
    cli = cli.resolve(strict=True)
    args = [str(cli)]
    if guard is not None:
        args = ['--import', str(guard.resolve(strict=True)), *args]
    client = MCPClient.from_dict({"mcpServers": {"socialmediascraper": {
        "command": node, "args": args,
        "env": {"SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
                "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0",
                "SOCIALMEDIASCRAPER_API_KEY": ""},
        "auth": None,
    }}})
    try:
        session = await client.create_session("socialmediascraper")
        tools = await session.list_tools()
        names = sorted(tool.name for tool in tools)
        assert names == ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']
        discovery = decode(await session.call_tool('search_operations', {'limit': 1}))
        assert discovery['total'] == 197 and discovery['request_sent'] is False
        operation = decode(await session.call_tool('inspect_operation', {'operation_id': 'tiktok_profile'}))
        assert 'handle' in operation['input_schema']['properties']
        preview_result = await session.call_tool('preview_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator'},
            'idempotency_key': 'mcp-use-offline-preview-001',
        })
        assert not preview_result.isError
        preview = decode(preview_result)
        assert preview['request_sent'] is False
        invalid_result = await session.call_tool('preview_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator', 'unexpected_field': True},
            'idempotency_key': 'mcp-use-invalid-preview-001',
        })
        assert invalid_result.isError and decode(invalid_result).get('error')
        denied_result = await session.call_tool('execute_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator'},
            'idempotency_key': 'mcp-use-disabled-check-001',
            'confirmed_unit_usd': preview['estimated_unit_usd'],
            'confirmed_price_version': preview['price_version'],
            'confirm_paid_request': True,
        })
        assert denied_result.isError
        assert 'disabled' in decode(denied_result)['error'].lower()
    finally:
        await client.close_all_sessions()
    return {
        'tools': names,
        'catalog_operations': discovery['total'],
        'discovery_passed': True,
        'inspection_passed': True,
        'preview_request_sent': False,
        'invalid_input_rejected': True,
        'execution_disabled': True,
        'llm_calls': 0,
        'provider_calls': 0,
        'paid_calls': 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', default='node', help='Node >=20 executable')
    parser.add_argument('--cli', type=Path, default=Path('node_modules/socialmediascraper-mcp/src/cli.js'))
    parser.add_argument('--guard', type=Path, help='Optional local network-denial preload for verification')
    options = parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(options.node, options.cli, options.guard), timeout=60)), indent=2))


if __name__ == '__main__':
    main()
