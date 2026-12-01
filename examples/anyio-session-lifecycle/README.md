# AnyIO ownership of two idle MCP sessions

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

MIT example for a Python application that owns several local MCP stdio clients and wants to close them together after planning. It uses real AnyIO task groups, real MCP sessions and real Node subprocesses, with no provider calls or model. Codex supplied AI assistance in development and verification.

## Lifecycle being demonstrated

Each of two tasks initializes its own stdio session, discovers the four actual adapter tools and completes one real `preview_request` with a clearly synthetic TikTok handle. The response must be GET and `request_sent: false`. Each task then sets an AnyIO Event and waits indefinitely. The parent waits for **both** events before cancelling the task group. No preview call is in flight at cancellation.

Cancellation propagates through each idle worker. Nested MCP/stdio contexts unwind before the worker records its finalization. After the task-group context returns, both worker cancellation markers and both finalization markers must exist. On the tested macOS system the example additionally identifies the two owned Node children by **this Python process PPID and the actual adapter CLI path** before cancellation, then checks both PIDs no longer exist afterwards. This is an OS observation; it does not use private AnyIO internals or manage unrelated processes. A 15-second failure bound prevents an indefinitely stuck demonstration; events, rather than sleeps, coordinate readiness.

This specifically tests cancellation **while idle, after successful previews**. It does not establish in-flight request cancellation, request rollback, persistent jobs, Trio, Windows process behavior, external service behavior or arbitrary MCP server cleanup.

## Installation

Recorded environment: CPython 3.13.5, AnyIO 4.16.0, Python MCP SDK 1.30.0, Node 22.22.3, macOS arm64. The 29-package hash lock is the already verified dependency subset of the retained Python environment; compiled hashes target this interpreter/platform. Resolve a platform-appropriate lock elsewhere. The recorded check reused that environment and the installed Node adapter; no new dependencies or clean reinstall were claimed for this example.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/anyio-session-lifecycle
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.lock

TASK_DIR="$(mktemp -d)"
touch "$TASK_DIR/user.npmrc" "$TASK_DIR/global.npmrc"
export NPM_CONFIG_USERCONFIG="$TASK_DIR/user.npmrc"
export NPM_CONFIG_GLOBALCONFIG="$TASK_DIR/global.npmrc"
export NPM_CONFIG_CACHE="$TASK_DIR/cache"
export NPM_CONFIG_REGISTRY=https://registry.npmjs.org/
MCP_PREFIX="$TASK_DIR/adapter"
npm install --prefix "$MCP_PREFIX" --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
EXAMPLE_NODE="$(command -v node)" EXAMPLE_CLI="$MCP_ENTRY" .venv/bin/python verify.py
.venv/bin/python session_lifecycle.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard deny_network.mjs
```

The Node archive is an actual GitHub **development prerelease**, not an npm registry publication. SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. The retained prefix had all 13 archive files matched byte for byte before reuse. Setup may download dependencies over the network, distinct from runtime provider access. Executable paths must refer to trusted local programs.

## Actual validation and synthetic data

The final file-based verifier ran **two real concurrent sessions, two completed preview calls, two cancelled idle workers, two unwound SDK contexts and two owned subprocesses reaped**. Both child socket guards and the parent Python audit guard observed zero outgoing connection attempts. Provider/model/paid calls: zero. See `runtime-validation.json`. PIDs are observations of that specific run, not reusable identifiers.

Handles `synthetic-anyio-0` and `synthetic-anyio-1` are invented examples, not collected profiles or actual API response records. No request is sent to the generated URL. The test does not validate live authentication, API responses, TLS or rate limits. Initial harness assembly hit a future-import ordering SyntaxError before spawning any MCP child; the harness was corrected before the final file-based test. That failed attempt is retained in the local evidence.

## Costs and boundaries

Each child has an empty API key, paid execution explicitly `false` and process budget `0`. The adapter discovers `search_operations`, `inspect_operation`, `preview_request` and `execute_request`; this example calls only preview. The optional test-only Node guard blocks outgoing sockets. It is not a general sandbox or security audit.

The bundled 197-operation catalog and estimates are the fixed `2026-11-23.2` snapshot, not live quotes, credit reservations or server-enforced billing caps. Current schemas can add optional price-version/response details under the same label. Free MIT installation/offline planning **does not include free data access**. Separately authorized actual execution needs your own key, prepaid credits and applicable charges: consult current [docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/). Hosted MCP OAuth and live service behavior were not tested. Generated API URLs are unsent plan metadata, not checked website landing pages.

Upstream: [AnyIO cancellation](https://anyio.readthedocs.io/en/stable/cancellation.html) and [task groups](https://anyio.readthedocs.io/en/stable/tasks.html).
