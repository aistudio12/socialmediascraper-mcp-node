"""Original MIT example: real mcp-agent routing, without attaching an LLM.

Official service: https://socialmediascraper.org/
Free offline planning is separate from paid, customer-key API execution.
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
from mcp_agent.app import MCPApp
from mcp_agent.agents.agent import Agent
from mcp_agent.config import Settings

PLANNING = {'search_operations', 'inspect_operation', 'preview_request'}

def decode(result: Any) -> dict[str, Any]:
    if isinstance(result.structuredContent, dict):
        return result.structuredContent
    texts = [x.text for x in result.content if x.type == 'text']
    if len(texts) != 1:
        raise ValueError('Expected exactly one JSON text content')
    data = json.loads(texts[0])
    if not isinstance(data, dict):
        raise ValueError('Expected JSON object')
    return data

async def run(node: str, cli: Path, guard: Path | None = None) -> dict[str, Any]:
    args = [str(cli.resolve(strict=True))]
    if guard:
        args = ['--import', str(guard.resolve(strict=True)), *args]
    settings = Settings(
        _env_file=None,
        execution_engine='asyncio',
        anthropic=None, bedrock=None, cohere=None, openai=None,
        lm_studio=None, azure=None, google=None, oauth=None,
        otel={'enabled': False, 'exporters': []},
        logger={'type': 'none', 'transports': ['none'], 'progress_display': False},
        usage_telemetry={'enabled': False, 'enable_detailed_telemetry': False},
        mcp={'servers': {'socialmediascraper': {
            'transport': 'stdio', 'command': node, 'args': args,
            'read_timeout_seconds': 20,
            'allowed_tools': PLANNING,
            'env': {'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
                    'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
                    'SOCIALMEDIASCRAPER_API_KEY': ''},
        }}},
    )
    app = MCPApp(name='socialmediascraper-offline-routing', settings=settings)
    async with app.run():
        async with Agent(name='contract-check',
                         instruction='Local schema and preview checks only.',
                         server_names=['socialmediascraper'],
                         context=app.context) as agent:
            assert agent.llm is None
            tools = await agent.list_tools()
            names = sorted(t.name for t in tools.tools)
            # Inspect actual names returned by this pinned framework; retain its namespace.
            selected = {}
            for suffix in PLANNING:
                matches = [n for n in names if n.endswith(suffix)]
                assert len(matches) == 1, (suffix, names)
                selected[suffix] = matches[0]
            assert len(names) == 3 and not any(n.endswith('execute_request') for n in names)
            catalog = decode(await agent.call_tool(selected['search_operations'], {'limit': 1}))
            assert catalog['total'] == 197 and catalog['request_sent'] is False
            schema = decode(await agent.call_tool(selected['inspect_operation'], {'operation_id': 'tiktok_profile'}))
            assert 'handle' in schema['input_schema']['properties']
            preview = await agent.call_tool(selected['preview_request'], {
                'operation_id': 'tiktok_profile',
                'parameters': {'handle': 'example_creator'},
                'idempotency_key': 'mcp-agent-offline-preview-001',
            })
            assert not preview.isError and decode(preview)['request_sent'] is False
            invalid = await agent.call_tool(selected['preview_request'], {
                'operation_id': 'tiktok_profile',
                'parameters': {'handle': 'example_creator', 'unexpected_field': True},
                'idempotency_key': 'mcp-agent-invalid-preview-001',
            })
            assert invalid.isError and decode(invalid).get('error')
    return {'exposed_tools': names, 'catalog_operations': catalog['total'],
            'inspection_passed': True, 'preview_request_sent': False,
            'invalid_input_rejected': True, 'agent_created': True,
            'llm_attached': False, 'model_calls': 0, 'provider_calls': 0,
            'paid_calls': 0, 'execution_tool_called': False,
            'hosted_oauth_tested': False}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', default='node')
    parser.add_argument('--cli', type=Path, required=True)
    parser.add_argument('--guard', type=Path)
    options = parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(options.node, options.cli, options.guard), 60)), indent=2))

if __name__ == '__main__':
    main()
