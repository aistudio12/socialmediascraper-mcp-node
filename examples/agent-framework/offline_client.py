"""MIT. Agent Framework MCPStdioTool component check; no Agent or model.

Official service: https://socialmediascraper.org/
Only synthetic/offline planning calls are made; provider execution is false/zero.
"""
from __future__ import annotations
import argparse
import asyncio
import json
import os
from pathlib import Path
from typing import Any

os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['OTEL_TRACES_EXPORTER'] = 'none'
os.environ['OTEL_METRICS_EXPORTER'] = 'none'
from agent_framework import MCPStdioTool
from agent_framework.exceptions import ToolExecutionException


def decode(contents: Any) -> dict[str, Any]:
    if isinstance(contents, str):
        value = json.loads(contents)
    else:
        texts = [c.text for c in contents if c.type == 'text' and c.text]
        if len(texts) != 1:
            raise ValueError('Expected one JSON text content block')
        value = json.loads(texts[0])
    if not isinstance(value, dict):
        raise ValueError('Expected object data, not executable instructions')
    return value


async def run(node: str, cli: Path, guard: Path) -> dict[str, Any]:
    tool = MCPStdioTool(
        name='SocialMediaScraper', command=node,
        args=['--import', str(guard.resolve(strict=True)), str(cli.resolve(strict=True))],
        env={'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
             'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
             'SOCIALMEDIASCRAPER_API_KEY': ''},
        load_prompts=False, request_timeout=20,
    )
    async with tool:
        names = sorted(f.name for f in tool.functions)
        assert names == ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']
        catalog = decode(await tool.call_tool('search_operations', limit=1))
        assert catalog['total'] == 197 and catalog['request_sent'] is False
        schema = decode(await tool.call_tool('inspect_operation', operation_id='tiktok_profile'))
        assert 'handle' in schema['input_schema']['properties']
        preview = decode(await tool.call_tool(
            'preview_request', operation_id='tiktok_profile',
            parameters={'handle': 'example_creator'}, idempotency_key='maf-synthetic-preview-001'))
        assert preview['request_sent'] is False
        invalid_rejected = False
        try:
            await tool.call_tool('preview_request', operation_id='tiktok_profile',
                                 parameters={'handle': 'example_creator', 'unexpected_field': True},
                                 idempotency_key='maf-invalid-preview-001')
        except ToolExecutionException as error:
            assert 'schema' in str(error).lower(), str(error)
            invalid_rejected = True
        assert invalid_rejected
    return {'loaded_mcp_functions': names, 'catalog_operations': 197, 'schema_passed': True,
            'preview_request_sent': False, 'invalid_input_tool_exception_observed': True,
            'agent_created': False, 'model_calls': 0, 'provider_calls': 0, 'paid_calls': 0,
            'execution_tool_called': False, 'hosted_oauth_tested': False}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', default='node')
    parser.add_argument('--cli', required=True, type=Path)
    parser.add_argument('--guard', required=True, type=Path)
    a = parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(a.node, a.cli, a.guard), timeout=60)), indent=2))


if __name__ == '__main__':
    main()
