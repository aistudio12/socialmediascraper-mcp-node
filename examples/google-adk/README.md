# Google ADK: model-free social-data request planning through MCP

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example uses Google ADK's genuine `McpToolset` and in-memory `InvocationContext`/`ToolContext` to discover a local MCP adapter, inspect one operation and preview synthetic input. It is useful before a developer enables a separately billable social-research workflow. It creates no Agent, Runner or model client and queries no live social data.

## Recorded versions and installation scope

Actually checked: **google-adk[mcp] 2.15.1**, **MCP 2.3.0**, **CPython 3.13.5/macOS arm64** and **Node 22.22.3**. The 62-package wheel-hash lock is a reference for this exact Python/platform combination, not a universal Linux/Windows lock. For another environment, resolve and verify appropriate dependencies from `requirements.in`; that ADK installation/runtime was not tested here. The ADK base package includes its mandatory Google GenAI/auth libraries; this example does not instantiate their clients or request optional provider/cloud integrations or model weights.

Download the six files in this directory into a dedicated folder. Node and Python must already be installed. On the recorded platform:

```sh
curl --fail --location --proto '=https' --tlsv1.2 \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz \
  --output socialmediascraper-mcp-0.1.1.tgz
echo '98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e  socialmediascraper-mcp-0.1.1.tgz' | shasum -a 256 -c -
MCP_PREFIX="$PWD/.node-planner"
mkdir -p "$MCP_PREFIX"
: > .npm-user-empty
: > .npm-global-empty
env -u NPM_TOKEN -u NODE_AUTH_TOKEN npm install --prefix "$MCP_PREFIX" \
  --userconfig "$PWD/.npm-user-empty" --globalconfig "$PWD/.npm-global-empty" \
  --registry https://registry.npmjs.org/ --ignore-scripts --no-audit --no-fund \
  "$PWD/socialmediascraper-mcp-0.1.1.tgz"
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
test "$MCP_ENTRY" = "$MCP_PREFIX/node_modules/socialmediascraper-mcp/src/cli.js"
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
PIP_CONFIG_FILE=/dev/null .venv/bin/python -m pip install \
  --index-url https://pypi.org/simple --only-binary=:all: --require-hashes \
  --no-cache-dir --no-compile -r requirements.lock
.venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_no_network.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The Node archive is an existing **GitHub development release**, not npm registry publication. Its metadata version is 0.1.1; the unchanged server's runtime identity is 0.1.0. These newer example files are outside that immutable archive. Resolving the CLI from the installed prefix also avoids a same-name repository checkout shadowing the installed package.

Fresh setup downloads dependencies. The actual experiment installed a fresh isolated Python environment from all 62 SHA-verified official wheels: 49 reused prior task caches and 13 were newly downloaded (7,737,565 bytes); `pip check` passed. It reused an already installed Node adapter whose 13 archive files matched the public archive byte-for-byte. Task footprint was about 84.5MB. No global Python/npm configuration was modified. These setup observations are separate from runtime network counts.

## What the real check does

1. An unfiltered ADK toolset connects through real stdio and discovers `search_operations`, `inspect_operation`, `preview_request` and `execute_request`, then closes.
2. A second toolset selects only the first three planning tools with `tool_filter`. A real ADK in-memory session and context are constructed; the context's `agent` is `None`.
3. `search_operations({"limit":1})` returns the fixed catalog's `total:197`.
4. `inspect_operation({"operation_id":"tiktok_profile"})` returns an input schema containing `handle`.
5. `preview_request` receives synthetic input below and returns `request_sent:false`.
6. Adding `unexpected_field:true` inside `parameters` produces an MCP tool-error result. Both toolsets are closed in `finally`.

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example_creator"},
  "idempotency_key": "adk-synthetic-001"
}
```

This is synthetic request-planning input, not a fetched creator profile. The real ADK wrapper, MCP client and Node server were used; responses were not mocked. The check observed zero Python socket attempts and two exited Node processes with zero socket attempts each. No model, provider or paid call ran, and `execute_request` was not called. The optional guards block outgoing sockets in the Python and Node test processes; they are verification aids, not a general sandbox or application authorization system.

`tool_filter` controls which tools ADK obtains; it is not server authorization. The launched server independently receives paid execution `false`, process budget `0` and an empty key. This example is a manually driven toolset compatibility check, not an ADK CLI/web session, an agent reasoning run, a Google endorsement or a hosted deployment. The cooperative 75-second runtime timeout excludes installation. ADK's own session-setup/recovery behavior remains in place.

## Using the result in a research workflow

For a creator briefing or transcript study, first discover a relevant operation, inspect its exact required alternatives and preview bounded synthetic/authorized inputs. Use the resulting method, schema and snapshot estimate to decide whether to prepare a customer-approved live request. Discovery does not establish that every operation was live-tested or that a planned request will succeed. No publishing, scheduling or private-account capability is implemented by this example.

The 197-operation catalog is a dated snapshot labeled `2026-11-23.2`, not a live quote, availability guarantee or population-wide finding. Free MIT adapter installation and offline planning do **not** include free API data. Live execution requires the customer's API key, prepaid credits, explicit local enablement, positive process budget and per-call confirmation. The process-local snapshot budget resets on restart and is not a provider-enforced/account-wide spending cap. Check current [API documentation](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before a paid request.

The separately documented hosted six-tool OAuth MCP was not exercised. This source example keeps the four-tool Node adapter's protocol and installation scope separate from the hosted service. Google ADK retains its own license; this original example follows the repository's MIT license. It was prepared with AI assistance for the authorized publisher, with claims limited to the recorded checks.
