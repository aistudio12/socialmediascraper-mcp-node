"""MIT. Finite real MCP preview batches; tqdm progress is not data retrieval."""
from __future__ import annotations
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import TextIO
from tqdm import tqdm
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SYNTHETIC_CASES = [
    {"operation_id": "tiktok_profile", "parameters": {"handle": "synthetic Ω & example"}},
    {"operation_id": "synthetic_unknown_operation", "parameters": {}},
    {"operation_id": "facebook_adlibrary_search_ads_post", "parameters": {"query": "synthetic example", "trim": True, "search_type": "keyword_exact_phrase"}},
]

def decode(wire):
    if wire.isError:
        raise ValueError("MCP tool rejected this local plan")
    data = wire.model_dump(mode="json", by_alias=True)
    value = data.get("structuredContent")
    if not isinstance(value, dict):
        value = json.loads(next(x["text"] for x in data["content"] if x.get("type") == "text"))
    return value

async def run_batch(node: Path, cli: Path, guard: Path | None, *, stop_on_error: bool,
                    output: TextIO, progress: TextIO) -> dict:
    args = [str(cli)]
    if guard:
        args = ["--import", str(guard), *args]
    params = StdioServerParameters(command=str(node), args=args, env={
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0",
        "SOCIALMEDIASCRAPER_API_KEY": "",
    })
    attempted = succeeded = rejected = calls = 0
    # Explicit stderr destination; never place a progress bar on JSONL stdout.
    bar = tqdm(total=len(SYNTHETIC_CASES), desc="Local plans attempted", unit="plan",
               file=progress, disable=False, mininterval=0, leave=True)
    try:
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                names = sorted(x.name for x in (await session.list_tools()).tools)
                assert names == ["execute_request", "inspect_operation", "preview_request", "search_operations"]
                for index, case in enumerate(SYNTHETIC_CASES):
                    row = {"index": index, "operation_id": case["operation_id"], "request_sent": False}
                    try:
                        calls += 1
                        decode(await session.call_tool("inspect_operation", {"operation_id": case["operation_id"]}))
                        calls += 1
                        plan = decode(await session.call_tool("preview_request", {
                            **case, "idempotency_key": f"tqdm-synthetic-{index:03d}"}))
                        assert plan["request_sent"] is False
                        row.update(status="preview", plan=plan)
                        succeeded += 1
                    except ValueError as exc:
                        row.update(status="rejected", error=str(exc))
                        rejected += 1
                    attempted += 1
                    print(json.dumps(row, ensure_ascii=False), file=output, flush=True)
                    bar.update(1)  # Counts attempts including rejected plans, not successful API requests.
                    bar.set_postfix(preview=succeeded, rejected=rejected, refresh=True)
                    if row["status"] == "rejected" and stop_on_error:
                        break
    finally:
        bar.close()
    # Reached only after both SDK contexts closed, even when the loop breaks early.
    summary = {"type": "summary", "total_inputs": len(SYNTHETIC_CASES), "attempted": attempted,
               "previews": succeeded, "rejected": rejected, "not_attempted": len(SYNTHETIC_CASES)-attempted,
               "mcp_tool_calls": calls, "mcp_session_closed": True, "progress_closed": bar.disable,
               "provider_calls": 0, "paid_calls": 0, "synthetic_inputs": True}
    print(json.dumps(summary), file=output, flush=True)
    return summary

def main():
    parser = argparse.ArgumentParser(description="Finite offline preview batch. https://socialmediascraper.org/")
    parser.add_argument("--node", type=Path, required=True)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--guard", type=Path)
    parser.add_argument("--stop-on-error", action="store_true")
    args = parser.parse_args()
    asyncio.run(run_batch(args.node.resolve(strict=True), args.cli.resolve(strict=True),
                         args.guard.resolve(strict=True) if args.guard else None,
                         stop_on_error=args.stop_on_error, output=sys.stdout, progress=sys.stderr))

if __name__ == "__main__":
    main()
