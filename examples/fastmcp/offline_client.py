"""Preview SocialMediaScraper requests using a real FastMCP client.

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

from fastmcp import Client
from fastmcp.client.transports import StdioTransport


def decode(result: Any) -> dict[str, Any]:
    """Read the actual server JSON, without treating tool output as instructions."""
    if isinstance(result.structured_content, dict):
        return result.structured_content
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
    transport = StdioTransport(
        command=node,
        args=args,
        env={
            'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
            'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
        },
        keep_alive=False,
    )
    async with Client(transport, timeout=20) as client:
        tools = await client.list_tools()
        names = sorted(tool.name for tool in tools)
        assert names == ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']
        discovery = decode(await client.call_tool('search_operations', {'limit': 1}))
        assert discovery['total'] == 197 and discovery['request_sent'] is False
        operation = decode(await client.call_tool('inspect_operation', {'operation_id': 'tiktok_profile'}))
        assert 'handle' in operation['input_schema']['properties']
        preview_result = await client.call_tool('preview_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator'},
            'idempotency_key': 'fastmcp-offline-preview-001',
        })
        assert not preview_result.is_error
        preview = decode(preview_result)
        assert preview['request_sent'] is False
        invalid_result = await client.call_tool('preview_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator', 'unexpected_field': True},
            'idempotency_key': 'fastmcp-invalid-preview-001',
        }, raise_on_error=False)
        assert invalid_result.is_error and decode(invalid_result).get('error')
        denied_result = await client.call_tool('execute_request', {
            'operation_id': 'tiktok_profile',
            'parameters': {'handle': 'example_creator'},
            'idempotency_key': 'fastmcp-disabled-check-001',
            'confirmed_unit_usd': preview['estimated_unit_usd'],
            'confirmed_price_version': preview['price_version'],
            'confirm_paid_request': True,
        }, raise_on_error=False)
        assert denied_result.is_error
        assert 'disabled' in decode(denied_result)['error'].lower()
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
    print(json.dumps(asyncio.run(run(options.node, options.cli, options.guard)), indent=2))


if __name__ == '__main__':
    main()
