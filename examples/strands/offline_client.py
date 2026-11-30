"""MIT. Real Strands MCP client preview, without an Agent or model.

Official service: https://socialmediascraper.org/
Synthetic request parameters; actual provider execution stays false/zero.
"""
from __future__ import annotations
import argparse
from datetime import timedelta
import json
import os
from pathlib import Path
from typing import Any

os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['OTEL_TRACES_EXPORTER'] = 'none'
os.environ['OTEL_METRICS_EXPORTER'] = 'none'
os.environ['AWS_EC2_METADATA_DISABLED'] = 'true'
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from strands.tools.mcp import MCPClient


def decode(result: dict[str, Any]) -> dict[str, Any]:
    value = result.get('structuredContent')
    if not isinstance(value, dict):
        texts = [block['text'] for block in result['content'] if 'text' in block]
        if len(texts) != 1:
            raise ValueError('Expected one JSON text content block')
        value = json.loads(texts[0])
    if not isinstance(value, dict):
        raise ValueError('Expected object data, not instructions')
    return value


def run(node: str, cli: Path, guard: Path) -> dict[str, Any]:
    params = StdioServerParameters(
        command=node,
        args=['--import', str(guard.resolve(strict=True)), str(cli.resolve(strict=True))],
        env={'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
             'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
             'SOCIALMEDIASCRAPER_API_KEY': ''},
    )
    client = MCPClient(lambda: stdio_client(params), startup_timeout=20)
    with client:
        names = sorted(tool.tool_name for tool in client.list_tools_sync())
        assert names == ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']
        allowed = ['search_operations', 'inspect_operation', 'preview_request']
        filtered = sorted(tool.tool_name for tool in client.list_tools_sync(tool_filters={'allowed': allowed}))
        assert filtered == sorted(allowed)
        def call(tool: str, data: dict[str, Any], label: str) -> tuple[dict[str, Any], dict[str, Any]]:
            result = client.call_tool_sync(tool_use_id=label, name=tool,
                                          arguments=data, read_timeout_seconds=timedelta(seconds=20))
            return result, decode(result)
        catalog_result, catalog = call('search_operations', {'limit': 1}, 'catalog')
        assert catalog_result['status'] == 'success' and catalog['total'] == 197
        schema_result, schema = call('inspect_operation', {'operation_id': 'tiktok_profile'}, 'schema')
        assert schema_result['status'] == 'success' and 'handle' in schema['input_schema']['properties']
        data = {'operation_id': 'tiktok_profile', 'parameters': {'handle': 'example_creator'},
                'idempotency_key': 'strands-synthetic-preview-001'}
        preview_result, preview = call('preview_request', data, 'preview')
        assert preview_result['status'] == 'success' and preview['request_sent'] is False
        invalid = {**data, 'parameters': {'handle': 'example_creator', 'unexpected_field': True}}
        bad_result, bad = call('preview_request', invalid, 'invalid')
        assert bad_result['status'] == 'error' and bad.get('error')
        execution = {**data, 'confirm_paid_request': True,
                     'confirmed_unit_usd': preview['estimated_unit_usd'],
                     'confirmed_price_version': preview['price_version']}
        denied_result, denied = call('execute_request', execution, 'disabled')
        assert denied_result['status'] == 'error' and 'disabled' in denied['error'].lower()
    return {'discovered_tools': names, 'filtered_tool_candidates': filtered, 'catalog_operations': 197,
            'schema_passed': True, 'preview_request_sent': False, 'invalid_input_rejected': True,
            'execution_disabled': True, 'agent_created': False, 'model_calls': 0,
            'provider_calls': 0, 'paid_calls': 0}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', default='node')
    parser.add_argument('--cli', required=True, type=Path)
    parser.add_argument('--guard', required=True, type=Path)
    a = parser.parse_args()
    print(json.dumps(run(a.node, a.cli, a.guard), indent=2))


if __name__ == '__main__':
    main()
