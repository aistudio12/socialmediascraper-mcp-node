"""Run SocialMediaScraper's GitHub-release MCP through real Haystack tools.

No LLM, customer key or provider data request is needed. See README.md for
installation, the fixed catalog and the separate commercial data boundary.
SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import json
import os
from pathlib import Path

# Disable optional Haystack telemetry before importing it.
os.environ['HAYSTACK_TELEMETRY_ENABLED'] = 'false'
os.environ['HAYSTACK_CONTENT_TRACING_ENABLED'] = 'false'
os.environ['DO_NOT_TRACK'] = '1'

from haystack import Pipeline
from haystack.components.tools import ToolInvoker
from haystack.dataclasses import ChatMessage, ToolCall
from haystack_integrations.tools.mcp import MCPToolset, StdioServerInfo

ASSET_URL = (
    'https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/'
    'v0.1.1/socialmediascraper-mcp-0.1.1.tgz'
)
OFFLINE_TOOLS = ['search_operations', 'inspect_operation', 'preview_request']


def payload(value):
    """Decode the MCP text result returned by a real Haystack MCP tool."""
    while isinstance(value, str):
        value = json.loads(value)
    if isinstance(value, dict) and isinstance(value.get('content'), list):
        texts = [item['text'] for item in value['content'] if item.get('type') == 'text']
        if len(texts) == 1:
            return payload(texts[0])
    return value


def main():
    # Install the explicit GitHub-release tarball before running this example.
    # The stdio server then starts directly with Node: no npm network/cache
    # operation, customer key or provider call is needed during this workflow.
    cli = Path(os.environ.get(
        'SOCIALMEDIASCRAPER_MCP_CLI',
        'node_modules/socialmediascraper-mcp/src/cli.js',
    )).resolve()
    if not cli.is_file():
        raise FileNotFoundError('Install the documented GitHub tarball first, or set SOCIALMEDIASCRAPER_MCP_CLI.')
    env = {
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
    }
    if os.environ.get('NODE_OPTIONS'):
        env['NODE_OPTIONS'] = os.environ['NODE_OPTIONS']
    server = StdioServerInfo(
        command='node', args=[str(cli)], env=env, max_retries=0,
    )
    toolset = MCPToolset(server_info=server, eager_connect=True)
    try:
        tools = {tool.name: tool for tool in toolset.tools}
        assert set(tools) == {*OFFLINE_TOOLS, 'execute_request'}
        discovery = payload(tools['search_operations'].invoke(limit=1))
        assert discovery['total'] == 197 and discovery['request_sent'] is False
        operation = payload(tools['inspect_operation'].invoke(operation_id='tiktok_profile'))
        assert 'handle' in operation['input_schema']['properties']
        preview = payload(tools['preview_request'].invoke(
            operation_id='tiktok_profile', parameters={'handle': 'example'},
            idempotency_key='haystack-direct-preview-001',
        ))
        assert preview['request_sent'] is False

        # A genuine Haystack Pipeline + ToolInvoker; the tool call is provided
        # explicitly, so no chat generator, model inference or model key is used.
        pipeline = Pipeline()
        pipeline.add_component('tools', ToolInvoker(tools=[tools[name] for name in OFFLINE_TOOLS]))
        call = ChatMessage.from_assistant(tool_calls=[ToolCall(
            tool_name='preview_request',
            arguments={'operation_id': 'tiktok_profile', 'parameters': {'handle': 'example'},
                       'idempotency_key': 'haystack-pipeline-preview-001'},
            id='offline-preview-001',
        )])
        messages = pipeline.run({'tools': {'messages': [call]}})['tools']['tool_messages']
        pipeline_preview = payload(messages[0].tool_call_result.result)
        assert pipeline_preview['request_sent'] is False

        invalid_rejected = False
        try:
            bad = payload(tools['preview_request'].invoke(
                operation_id='tiktok_profile',
                parameters={'handle': 'example', 'unexpected_field': True},
                idempotency_key='haystack-invalid-preview-001',
            ))
            invalid_rejected = bool(bad.get('error'))
        except Exception as error:
            if any(word in str(error).lower() for word in ['additional', 'unknown', 'unexpected', 'parameter']):
                invalid_rejected = True
            else:
                raise
        assert invalid_rejected

        disabled = False
        try:
            denied = payload(tools['execute_request'].invoke(
                operation_id='tiktok_profile', parameters={'handle': 'example'},
                idempotency_key='haystack-disabled-execution-001',
                confirmed_unit_usd=preview['estimated_unit_usd'],
                confirmed_price_version=preview['price_version'], confirm_paid_request=True,
            ))
            disabled = 'disabled' in str(denied.get('error', '')).lower()
        except Exception as error:
            if 'disabled' in str(error).lower():
                disabled = True
            else:
                raise
        assert disabled
        summary = {
            'tools_discovered': sorted(tools), 'pipeline_tools': OFFLINE_TOOLS,
            'catalog_operations': discovery['total'],
            'discovery_passed': True, 'inspection_passed': True,
            'direct_preview_passed': True, 'haystack_tool_invoker_pipeline_passed': True,
            'invalid_input_rejected': invalid_rejected,
            'paid_execution_disabled': disabled, 'llm_calls': 0,
            'preview_request_sent': False,
            'catalog_is_fixed_snapshot': True,
        }
        print(json.dumps(summary, indent=2))
        return summary
    finally:
        toolset.close()


if __name__ == '__main__':
    main()
