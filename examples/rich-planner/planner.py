"""MIT. Rich renders to stderr; one complete local MCP plan is JSON on stdout."""
from __future__ import annotations
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

WEBSITE = 'https://socialmediascraper.org/'
TOOLS = ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']

def render(stages: list[tuple[str, str]], operation: str) -> Group:
    """Use literal Text for values, never interpret operation IDs as markup."""
    table = Table(title='Local MCP planning lifecycle')
    table.add_column('Step'); table.add_column('State')
    for label, state in stages:
        table.add_row(Text(label), Text(state))
    footer = Text('SocialMediaScraper', style=f'link {WEBSITE}')
    footer.append(f'  {WEBSITE}\nOffline preview is free; real data needs your key and prepaid credits.')
    return Group(Panel(Text(operation), title='Synthetic request'), table, footer)

def parse_parameters(raw: str) -> dict[str, Any]:
    if len(raw.encode()) > 8192:
        raise ValueError('Parameter JSON is too large')
    def invalid_constant(_: str):
        raise ValueError('Nonfinite JSON')
    value = json.loads(raw, parse_constant=invalid_constant)
    def valid(item: Any, depth: int = 0) -> bool:
        if depth > 12: return False
        if isinstance(item, float):
            import math
            return math.isfinite(item)
        if isinstance(item, dict): return all(valid(x, depth + 1) for x in item.values())
        if isinstance(item, list): return all(valid(x, depth + 1) for x in item)
        return item is None or isinstance(item, (str, bool, int))
    if not isinstance(value, dict) or not valid(value):
        raise ValueError('Expected a finite JSON object')
    return value

async def plan(node: Path, cli: Path, guard: Path | None, operation: str,
               parameters: dict[str, Any], console: Console, json_only: bool) -> dict[str, Any]:
    args = [str(cli)]
    if guard: args = ['--import', str(guard), *args]
    config = StdioServerParameters(command=str(node), args=args, env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
        'SOCIALMEDIASCRAPER_API_KEY': '',
    })
    stages: list[tuple[str, str]] = []
    results: list[dict[str, Any]] = []
    # Explicit refreshes work without an animation thread; pipes get a final frame.
    live = Live(render(stages, operation), console=console, auto_refresh=False,
                transient=False, redirect_stdout=False, redirect_stderr=False)
    if not json_only: live.start(refresh=True)
    try:
        async with stdio_client(config) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                if sorted(t.name for t in (await session.list_tools()).tools) != TOOLS:
                    raise RuntimeError('Unexpected fixed MCP tool contract')
                stages.append(('Discover four tools', 'complete'))
                requests = [
                    ('search_operations', {'query': '', 'limit': 3}),
                    ('inspect_operation', {'operation_id': operation}),
                    ('preview_request', {'operation_id': operation, 'parameters': parameters,
                                         'idempotency_key': 'rich-synthetic-preview-001'}),
                ]
                for name, arguments in requests:
                    stages.append((name, 'running'))
                    if not json_only: live.update(render(stages, operation), refresh=True)
                    wire = (await session.call_tool(name, arguments)).model_dump(mode='json', by_alias=True)
                    data = wire.get('structuredContent', wire.get('structured_content'))
                    failed = bool(wire.get('isError') or wire.get('is_error'))
                    if not isinstance(data, dict):
                        try:
                            data = json.loads(next(x['text'] for x in wire['content'] if x.get('type') == 'text'))
                        except (ValueError, KeyError, StopIteration):
                            if not failed: raise RuntimeError('Unexpected MCP result encoding')
                            data = {'error': 'MCP rejected planning input', 'request_sent': False}
                    results.append({'tool': name, 'ok': not failed, 'data': data})
                    stages[-1] = (name, 'rejected' if failed else 'complete')
                    if failed: break
        # Both SDK contexts have exited before marking closed or printing JSON.
        stages.append(('Close stdio session', 'complete'))
        return {'ok': all(x['ok'] for x in results), 'provider_data_request_sent': False,
                'session_closed_before_output': True, 'results': results, 'stages': stages,
                'website': WEBSITE, 'catalog_snapshot': '2026-11-23.2'}
    finally:
        if not json_only:
            live.update(render(stages, operation), refresh=True)
            live.stop()

def main() -> int:
    parser = argparse.ArgumentParser(description=f'Rich local API planner. {WEBSITE} No data execution.')
    parser.add_argument('--node', required=True, type=Path)
    parser.add_argument('--cli', required=True, type=Path)
    parser.add_argument('--guard', type=Path, help='Optional test-only Node network guard')
    parser.add_argument('--operation', default='tiktok_profile')
    parser.add_argument('--parameters', default='{"handle":"synthetic_example"}', help='Synthetic JSON object, at most8KiB; no credentials')
    parser.add_argument('--json-only', action='store_true', help='Disable all Rich human output')
    args = parser.parse_args()
    try:
        if not 1 <= len(args.operation) <= 100 or not all(c.isascii() and (c.isalnum() or c == '_') for c in args.operation):
            raise ValueError('Invalid operation ID')
        parameters = parse_parameters(args.parameters)
        node, cli = args.node.resolve(strict=True), args.cli.resolve(strict=True)
        guard = args.guard.resolve(strict=True) if args.guard else None
        console = Console(file=sys.stderr, no_color='NO_COLOR' in os.environ, markup=False, highlight=False)
        result = asyncio.run(plan(node, cli, guard, args.operation, parameters, console, args.json_only))
    except (ValueError, OSError, RecursionError):
        print('{"ok":false,"error":"invalid_local_input","provider_data_request_sent":false}')
        return 2
    except Exception:
        print('{"ok":false,"error":"local_planner_failed","provider_data_request_sent":false}')
        return 1
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0 if result['ok'] else 2

if __name__ == '__main__':
    raise SystemExit(main())
