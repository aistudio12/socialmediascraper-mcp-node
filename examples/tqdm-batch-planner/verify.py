"""MIT. Real stdio fixture, no mock session or provider request."""
import asyncio
import importlib.metadata
import io
import json
import os
from pathlib import Path
import sys
from batch_preview import run_batch

blocked = 0
def audit(event, args):
    global blocked
    if event == "socket.connect":
        blocked += 1
        raise RuntimeError("Network disabled for offline verification")
sys.addaudithook(audit)
node = Path(os.environ["EXAMPLE_NODE"])
cli = Path(os.environ["EXAMPLE_CLI"])
guard = Path(__file__).with_name("deny_network.mjs").resolve()
results = []
for stop in (False, True):
    output, progress = io.StringIO(), io.StringIO()
    summary = asyncio.run(run_batch(node, cli, guard, stop_on_error=stop, output=output, progress=progress))
    rows = [json.loads(line) for line in output.getvalue().splitlines()]
    assert len(rows) == summary["attempted"] + 1
    assert [r["status"] for r in rows[:-1]] == (["preview", "rejected"] if stop else ["preview", "rejected", "preview"])
    assert summary["attempted"] == (2 if stop else 3)
    assert summary["mcp_tool_calls"] == (3 if stop else 5)
    assert summary["not_attempted"] == (1 if stop else 0)
    assert summary["mcp_session_closed"] and summary["progress_closed"]
    assert "Local plans attempted" in progress.getvalue()
    assert ("100%" if not stop else "67%") in progress.getvalue()
    assert all(r["request_sent"] is False for r in rows[:-1])
    if not stop:
        assert rows[0]["plan"]["method"] == "GET"
        assert rows[2]["plan"]["method"] == "POST"
        assert rows[2]["plan"]["body"]["trim"] is True
    results.append({"stop_on_error": stop, "summary": summary, "jsonl_records": len(rows),
                    "stderr_progress_present": True, "stdout_json_only": True})
assert blocked == 0
print(json.dumps({"python":sys.version.split()[0], "tqdm":importlib.metadata.version("tqdm"),
                  "mcp":importlib.metadata.version("mcp"), "sessions":2, "tool_calls":8,
                  "results":results, "parent_network_attempts":blocked,
                  "provider_calls":0,"paid_calls":0,"model_calls":0},indent=2))
