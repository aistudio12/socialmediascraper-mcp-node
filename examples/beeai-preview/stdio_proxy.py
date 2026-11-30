"""Original MIT transparent stdio relay. Audit method/tool names, never arguments."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

IMAGE = "ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862"
audit_path = Path(sys.argv[1])
container_name = sys.argv[2]
audit = {"methods": {}, "tools": []}


def persist():
    tmp = audit_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(audit), encoding="utf-8")
    os.replace(tmp, audit_path)


persist()
proc = subprocess.Popen(
    ["docker", "run", "--name", container_name, "--rm", "-i", "--network=none",
     "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges", IMAGE],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=sys.stderr,
)


def forward_input():
    try:
        for line in sys.stdin.buffer:
            message = json.loads(line)
            method = message.get("method")
            if method:
                audit["methods"][method] = audit["methods"].get(method, 0) + 1
            if method == "tools/call":
                audit["tools"].append(message.get("params", {}).get("name"))
            persist()  # Record before forwarding, so received replies imply a durable count.
            proc.stdin.write(line)
            proc.stdin.flush()
    except (BrokenPipeError, OSError):
        pass
    finally:
        proc.stdin.close()


thread = threading.Thread(target=forward_input, daemon=True)
thread.start()
try:
    for line in proc.stdout:
        sys.stdout.buffer.write(line)
        sys.stdout.buffer.flush()
finally:
    proc.stdout.close()
    code = proc.wait(timeout=15)
    persist()
sys.exit(code)
