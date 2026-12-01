"""MIT. AnyIO cancels two idle real MCP sessions after completed previews."""
from __future__ import annotations
import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def demonstrate(node: Path, cli: Path, guard: Path) -> dict:
    ready = [anyio.Event(), anyio.Event()]
    previews, cancelled, unwound = [], [], []
    child_pids = []

    async def worker(index: int) -> None:
        params = StdioServerParameters(command=str(node), args=["--import", str(guard), str(cli)],
            env={"SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS":"false",
                 "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD":"0", "SOCIALMEDIASCRAPER_API_KEY":""})
        try:
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = sorted(t.name for t in (await session.list_tools()).tools)
                    assert tools == ["execute_request","inspect_operation","preview_request","search_operations"]
                    wire = await session.call_tool("preview_request", {
                        "operation_id":"tiktok_profile",
                        "parameters":{"handle":f"synthetic-anyio-{index}"},
                        "idempotency_key":f"anyio-synthetic-{index:04d}"})
                    assert not wire.isError
                    data = wire.model_dump(mode="json", by_alias=True)
                    plan = data.get("structuredContent")
                    if not isinstance(plan, dict):
                        plan = json.loads(next(x["text"] for x in data["content"] if x.get("type") == "text"))
                    assert plan["request_sent"] is False and plan["method"] == "GET"
                    previews.append({"worker":index, "request_sent":False, "method":plan["method"]})
                    ready[index].set()  # Preview has completed; no request is in flight.
                    try:
                        await anyio.sleep_forever()
                    except anyio.get_cancelled_exc_class():
                        cancelled.append(index)
                        raise
        finally:
            unwound.append(index)  # Reached after the SDK/stdio contexts unwind.

    with anyio.fail_after(15):
        async with anyio.create_task_group() as group:
            for index in range(2):
                group.start_soon(worker, index)
            for event in ready:
                await event.wait()
            # macOS/Linux process observation, not a portable Windows assertion.
            for line in subprocess.check_output(["ps","-axo","pid=,ppid=,args="], text=True).splitlines():
                fields = line.strip().split(None, 2)
                if len(fields) == 3 and int(fields[1]) == os.getpid() and str(cli) in fields[2]:
                    child_pids.append(int(fields[0]))
            assert len(child_pids) == 2, "Expected exactly two owned adapter subprocesses"
            group.cancel_scope.cancel()
    assert sorted(cancelled) == [0,1] and sorted(unwound) == [0,1]
    reaped = []
    for pid in child_pids:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            reaped.append(pid)
        else:
            raise AssertionError("Owned subprocess still exists after SDK cleanup")
    assert len(reaped) == 2
    return {"anyio":importlib.metadata.version("anyio"), "mcp":importlib.metadata.version("mcp"),
            "backend":"asyncio", "real_sessions":2, "real_preview_calls":2,
            "previews":sorted(previews,key=lambda row:row["worker"]),
            "cancelled_idle_workers":sorted(cancelled), "sdk_contexts_unwound":sorted(unwound),
            "owned_child_pids":child_pids, "owned_subprocesses_reaped":len(reaped),
            "provider_calls":0, "paid_calls":0,
            "scope":"cancellation while idle after completed previews; not in-flight request cancellation"}

def main() -> None:
    parser = argparse.ArgumentParser(description="Offline AnyIO session ownership. https://socialmediascraper.org/")
    parser.add_argument("--node",type=Path,required=True)
    parser.add_argument("--cli",type=Path,required=True)
    parser.add_argument("--guard",type=Path,required=True)
    args = parser.parse_args()
    print(json.dumps(anyio.run(demonstrate,args.node.resolve(strict=True),
          args.cli.resolve(strict=True),args.guard.resolve(strict=True),backend="asyncio"),indent=2))

if __name__ == "__main__":
    main()
