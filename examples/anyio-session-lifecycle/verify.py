"""MIT. Guarded real AnyIO/stdio lifecycle check, no mock MCP."""
import anyio
import json
import os
from pathlib import Path
import sys
from session_lifecycle import demonstrate
attempts = []
def audit(event, args):
    if event == "socket.connect":
        attempts.append(event)
        raise RuntimeError("Network disabled for offline validation")
sys.addaudithook(audit)
result = anyio.run(demonstrate, Path(os.environ["EXAMPLE_NODE"]).resolve(strict=True),
                  Path(os.environ["EXAMPLE_CLI"]).resolve(strict=True),
                  Path(__file__).with_name("deny_network.mjs").resolve(), backend="asyncio")
assert attempts == []
result["parent_socket_attempts"] = len(attempts)
print(json.dumps(result, indent=2))
