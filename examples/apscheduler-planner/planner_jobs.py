"""MIT. Two finite APScheduler 3 date jobs; local planning, never data execution."""
from __future__ import annotations
import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED, EVENT_SCHEDULER_SHUTDOWN
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class PlanningRejected(Exception):
    """A normal input rejection surfaced as a scheduler job-error event."""

async def demonstrate(node: Path, cli: Path, guard: Path | None = None) -> dict[str, Any]:
    """Run finite in-memory jobs, consume real events, and observe shutdown."""
    loop = asyncio.get_running_loop()
    completed = asyncio.Event()
    stopped = asyncio.Event()
    events: list[dict[str, Any]] = []
    stats: dict[str, Any] = {'started': 0, 'closed': 0, 'tools': []}
    scheduler = AsyncIOScheduler(event_loop=loop, timezone=timezone.utc,
                                  job_defaults={'max_instances': 1, 'coalesce': True, 'misfire_grace_time': 5})

    async def offline_plan(operation: str) -> dict[str, Any]:
        args = [str(cli)]
        if guard: args = ['--import', str(guard), *args]
        config = StdioServerParameters(command=str(node), args=args, env={
            'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS': 'false',
            'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD': '0',
            'SOCIALMEDIASCRAPER_API_KEY': '',
        })
        stats['started'] += 1
        results = []
        failed = False
        try:
            async with stdio_client(config) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    names = sorted(t.name for t in (await session.list_tools()).tools)
                    if names != ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']:
                        raise RuntimeError('Unexpected fixed adapter contract')
                    requests = [('inspect_operation', {'operation_id': operation})]
                    if operation == 'tiktok_profile':
                        requests = [('search_operations', {'query': '', 'limit': 3}), *requests,
                                    ('preview_request', {'operation_id': operation, 'parameters': {'handle': 'synthetic_example'}, 'idempotency_key': 'apscheduler-synthetic-001'})]
                    for name, arguments in requests:
                        stats['tools'].append(name)
                        wire = (await session.call_tool(name, arguments)).model_dump(mode='json', by_alias=True)
                        failed = bool(wire.get('isError') or wire.get('is_error'))
                        data = wire.get('structuredContent', wire.get('structured_content'))
                        if not isinstance(data, dict):
                            try: data = json.loads(next(x['text'] for x in wire['content'] if x.get('type') == 'text'))
                            except (ValueError, KeyError, StopIteration):
                                if not failed: raise RuntimeError('Unexpected MCP result encoding')
                                data = {'error': 'Planning input rejected', 'request_sent': False}
                        results.append({'tool': name, 'ok': not failed, 'data': data})
                        if failed: break
        finally:
            stats['closed'] += 1
        # The expected failure is raised after the owned client has closed.
        if failed: raise PlanningRejected('Synthetic unknown operation rejected after session close')
        return {'provider_data_request_sent': False, 'results': results, 'session_closed': True}

    def observe(event):
        if event.code == EVENT_SCHEDULER_SHUTDOWN:
            stopped.set()
            return
        if event.code == EVENT_JOB_EXECUTED:
            events.append({'job_id': event.job_id, 'event': 'executed', 'result': event.retval})
        elif event.code == EVENT_JOB_ERROR:
            events.append({'job_id': event.job_id, 'event': 'error', 'exception_type': type(event.exception).__name__})
        if len(events) == 2: completed.set()

    scheduler.add_listener(observe, EVENT_JOB_EXECUTED | EVENT_JOB_ERROR | EVENT_SCHEDULER_SHUTDOWN)
    run_at = datetime.now(timezone.utc) + timedelta(milliseconds=150)
    scheduler.add_job(offline_plan, 'date', run_date=run_at, args=['tiktok_profile'], id='synthetic-preview')
    scheduler.add_job(offline_plan, 'date', run_date=run_at, args=['unknown_operation_123'], id='synthetic-rejection')
    try:
        scheduler.start()
        await asyncio.wait_for(completed.wait(), timeout=15)
        remaining = len(scheduler.get_jobs())
    finally:
        if scheduler.running:
            scheduler.shutdown(wait=True)
            await asyncio.wait_for(stopped.wait(), timeout=5)
    return {'website': 'https://socialmediascraper.org/', 'events': events, 'mcp_stats': stats,
            'remaining_jobs': remaining, 'shutdown_event_observed': stopped.is_set(),
            'provider_data_request_sent': False, 'finite_date_jobs': 2,
            'job_store': 'default in-memory only', 'persistent_or_recurring': False}

def main():
    parser = argparse.ArgumentParser(description='Finite offline MCP planning jobs. https://socialmediascraper.org/')
    parser.add_argument('--node', required=True, type=Path)
    parser.add_argument('--cli', required=True, type=Path)
    parser.add_argument('--guard', type=Path, help='Optional verification-only Node socket guard')
    options = parser.parse_args()
    result = asyncio.run(demonstrate(options.node.resolve(strict=True), options.cli.resolve(strict=True), options.guard.resolve(strict=True) if options.guard else None))
    print(json.dumps(result, allow_nan=False))

if __name__ == '__main__': main()
