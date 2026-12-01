"""MIT. Genuine MCP plans, real HTTPX serialization, explicitly synthetic transport."""
from __future__ import annotations
import argparse
import asyncio
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CASES = [
    ('tiktok_profile', {'handle': 'synthetic example & Ω'}),
    ('facebook_adlibrary_search_ads_post', {'query': 'synthetic Ω & example', 'trim': True, 'search_type': 'keyword_exact_phrase'}),
]

def build_preview_request(client: httpx.Client, plan: dict[str, Any]) -> httpx.Request:
    """Build a request object only; the caller supplies an explicit test transport."""
    url = urlsplit(plan.get('url', ''))
    if (plan.get('request_sent') is not False or plan.get('method') not in {'GET', 'POST'}
        or url.scheme != 'https' or url.hostname != 'socialmediascraper.org'
        or url.username or url.password or url.port not in (None, 443)
        or not url.path.startswith('/v1/') or url.fragment):
        raise ValueError('Unsupported fixed local preview')
    body = plan.get('body')
    if plan['method'] == 'GET' and body is not None:
        raise ValueError('GET preview must not have a body')
    if plan['method'] == 'POST' and not isinstance(body, dict):
        raise ValueError('POST preview must have an object body')
    kwargs = {'json': body} if plan['method'] == 'POST' else {}
    # No Authorization header or credential input. Never send with a default transport.
    return client.build_request(plan['method'], plan['url'], headers={'X-Preview-Only': 'synthetic'}, **kwargs)

async def collect_plans(node: Path, cli: Path, guard: Path | None) -> list[dict[str, Any]]:
    argv = [str(cli)]
    if guard: argv = ['--import', str(guard), *argv]
    params = StdioServerParameters(command=str(node), args=argv, env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
        'SOCIALMEDIASCRAPER_API_KEY': '',
    })
    plans = []
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            assert sorted(t.name for t in (await session.list_tools()).tools) == ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']
            for index, (operation, arguments) in enumerate(CASES):
                for name, values in [('inspect_operation', {'operation_id': operation}),
                    ('preview_request', {'operation_id': operation, 'parameters': arguments, 'idempotency_key': f'httpx-synthetic-{index:03d}'})]:
                    wire = (await session.call_tool(name, values)).model_dump(mode='json', by_alias=True)
                    if wire.get('isError') or wire.get('is_error'): raise ValueError('Fixed synthetic planning input rejected')
                    data = wire.get('structuredContent', wire.get('structured_content'))
                    if not isinstance(data, dict): data = json.loads(next(x['text'] for x in wire['content'] if x.get('type') == 'text'))
                    if name == 'preview_request': plans.append(data)
    return plans  # both SDK contexts already closed

def demonstrate(plans: list[dict[str, Any]]) -> dict[str, Any]:
    captured = []
    def synthetic_handler(request: httpx.Request) -> httpx.Response:
        request.read()
        captured.append({'method': request.method, 'host': request.url.host,
                         'query': dict(request.url.params), 'body': request.content.decode(),
                         'has_authorization': 'authorization' in request.headers,
                         'content_type': request.headers.get('content-type')})
        # This is deliberately invented local test data, not a SocialMediaScraper payload.
        return httpx.Response(200, json={'synthetic_transport_response': True, 'method': request.method})

    transport = httpx.MockTransport(synthetic_handler)
    responses = []
    with httpx.Client(transport=transport, trust_env=False, follow_redirects=False) as client:
        for plan in plans:
            request = build_preview_request(client, plan)
            response = client.send(request)
            responses.append(response.json())
        rejected = 0
        for change in [
            {'url': 'http://socialmediascraper.org/v1/demo'},
            {'url': 'https://example.invalid/v1/demo'},
            {'url': 'https://socialmediascraper.org:8443/v1/demo'},
            {'url': 'https://synthetic:placeholder@socialmediascraper.org/v1/demo'},
            {'url': 'https://socialmediascraper.org/docs/'},
            {'url': plans[0]['url'] + '#fragment'},
            {'method': 'DELETE'}, {'request_sent': True}, {'body': {'unexpected': True}},
        ]:
            try: build_preview_request(client, {**plans[0], **change})
            except ValueError: rejected += 1
            else: raise AssertionError('Expected local preview-envelope rejection')
        assert rejected == 9 and len(captured) == 2
    assert captured[0]['method'] == 'GET' and captured[0]['query']['handle'] == CASES[0][1]['handle']
    assert captured[0]['body'] == ''
    assert captured[1]['method'] == 'POST' and json.loads(captured[1]['body']) == CASES[1][1]
    assert captured[1]['content_type'] == 'application/json'
    assert not any(item['has_authorization'] for item in captured)
    assert all(item['host'] == 'socialmediascraper.org' for item in captured)
    assert all(item['synthetic_transport_response'] for item in responses)
    assert client.is_closed
    return {'website': 'https://socialmediascraper.org/', 'httpx': httpx.__version__,
            'mcp_plans': len(plans), 'mcp_session_closed_before_serialization': True,
            'captured_mock_requests': captured, 'synthetic_responses': responses,
            'invalid_plan_envelopes_rejected_without_transport': rejected,
            'httpx_client_closed': client.is_closed, 'transport': 'MockTransport, memory only',
            'provider_data_request_sent': False, 'providerCalls': 0, 'paidCalls': 0, 'modelCalls': 0}

def main():
    parser = argparse.ArgumentParser(description='Offline HTTPX/MCP serialization demonstration. https://socialmediascraper.org/')
    parser.add_argument('--node', type=Path, required=True)
    parser.add_argument('--cli', type=Path, required=True)
    parser.add_argument('--guard', type=Path)
    options = parser.parse_args()
    plans = asyncio.run(collect_plans(options.node.resolve(strict=True), options.cli.resolve(strict=True), options.guard.resolve(strict=True) if options.guard else None))
    print(json.dumps(demonstrate(plans), ensure_ascii=False, allow_nan=False))

if __name__ == '__main__': main()
