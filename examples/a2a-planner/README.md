# Local A2A 1.0 request planning over the SocialMediaScraper MCP adapter

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example implements a deterministic **local A2A JSON-RPC 1.0 service** with the official Python SDK. A standard A2A client fetches its Agent Card and sends JSON text messages. Valid planning messages invoke a genuine local Node MCP server through stdio. The service supports only catalog discovery, schema inspection and request preview; it does not expose data execution or use a model.

The Agent Card's endpoint is your actual loopback server address. This repository does not supply a hosted A2A endpoint on the official website, a registry listing or an identity/security attestation.

## Recorded versions and installation scope

Actually checked: **a2a-sdk[http-server] 1.4.0**, **MCP 2.3.0**, **Uvicorn 0.55.0**, **CPython 3.13.5/macOS arm64** and **Node 22.22.3**. The 44-package wheel-hash reference lock selects wheels for that Python/platform combination. It is not a universal Linux/Windows lock. Use the direct versions in `requirements.in` to resolve and verify a suitable lock elsewhere; those A2A environments were not tested here.

Download these six example files into a dedicated folder. On the recorded platform, with Node and Python already installed:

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
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_a2a.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The Node archive is the existing **GitHub development release v0.1.1**, not npm registry publication. Its metadata version is 0.1.1; the unchanged server runtime reports 0.1.0. These new source example files are not inside that immutable archive.

Installation in the recorded experiment used a fresh private Python environment with all 44 official wheel hashes checked: 40 reused existing task caches and four were newly downloaded (636,024 bytes). `pip check` passed; task footprint was about 49.3MB. It reused the previously installed Node adapter after checking all 13 archive files byte-for-byte against the public archive's SHA-256-verified contents. Fresh setup downloads are separate from guarded runtime counts.

## Serve the local endpoint

`verify_a2a.py` starts its own temporary loopback server and runs the real SDK client; it does not need a separately running service. To run the standalone CLI for your own caller instead:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python planning_service.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs" --port 8766
```

In another terminal, the Agent Card is at `http://127.0.0.1:8766/.well-known/agent-card.json`; the JSON-RPC binding is `http://127.0.0.1:8766/`. The standalone CLI's startup, real card response and normal Ctrl-C shutdown were checked separately. No MCP child starts for the card-only request. An initial test-harness expectation of exit zero after SIGTERM was corrected to the CLI's normal Ctrl-C flow; service/runtime code did not change.

Use the official SDK's `A2ACardResolver`, `create_client` with `ClientConfig(streaming=False, supported_protocol_bindings=['JSONRPC'])`, `new_text_message` and `SendMessageRequest`, as shown in the runnable verifier. Its messages use the current SDK's protobuf types. A valid message text is JSON like:

```json
{
  "action": "preview",
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example_creator"},
  "idempotency_key": "a2a-synthetic-001"
}
```

The handle is synthetic and no profile is fetched. The other accepted message shapes are `{"action":"search","query":"","limit":1}` and `{"action":"inspect","operation_id":"tiktok_profile"}`. Message text is capped at 8,192 UTF-8 bytes, search limit at 25, operation IDs at 100 characters and idempotency keys at 128 characters. These are message/application limits, not a general HTTP ingress/body-size or production resource guarantee.

## Actual end-to-end checks

The genuine A2A client used real HTTP to a real Uvicorn/Starlette service built with the SDK's `create_agent_card_routes`, `create_jsonrpc_routes`, `DefaultRequestHandler` and an original `AgentExecutor`. Each valid action opened a genuine MCP client/server stdio session, verified four advertised tools and invoked a fixed planning-tool name. Responses were not mocked.

| Case | Observed behavior |
| --- | --- |
| Agent Card | Fetched over HTTP; actual loopback URL, JSONRPC/protocol1.0, three planning skills and official API docs URL |
| Search | MCP returned `total:197` from the bundled catalog |
| Inspect | Actual `tiktok_profile` input schema contained `handle` |
| Synthetic preview | MCP returned `request_sent:false` |
| Unknown nested parameter | MCP tool-error became an A2A business result with `ok:false` |
| `execute_request` action | Rejected by the action discriminator before any MCP call |
| Extra top-level `api_key` field | Rejected without echoing the synthetic value |
| Malformed JSON / oversized message | Rejected without forwarding to MCP |

There were **nine HTTP responses, all 200**, but some were intentional business errors inside normal A2A Messages. A caller must inspect `ok` and the result; HTTP transport success does not mean a request plan is valid or a data request ran. Four MCP sessions opened and closed; forwarded tools were search, inspect, preview and one invalid preview. Python observed one intentional private loopback connection and **zero external socket attempts**. All four exited Node processes observed zero socket attempts. No model, provider or paid call ran, and the execution tool was never invoked.

## Limits, authentication and cost

This example is a local, immediate-message planning service. Streaming, durable Tasks, cancellation behavior, push notifications, extended cards, signed identity, production authentication and other hosts/transports were not tested. The default card does not advertise streaming or push notifications. It has no customer-key field or data-execution action. It is not a model-backed reasoning agent or an upstream A2A integration approval.

A fixed action allowlist selects the three planning tools; raw MCP execution still exists on the separate adapter and is not authorized by an A2A card or tool filter. Every launched server independently receives execution `false`, process budget `0` and an empty key. The optional socket guards are verification aids, not a general sandbox. The verifier's cooperative 90-second timeout excludes installation.

The 197-operation catalog is a historical snapshot labeled `2026-11-23.2`, not a live price, availability or data-quality guarantee. Installing the MIT code and previewing requests is free; actual SocialMediaScraper data requires the customer's API key, prepaid credits and current per-operation charges through a separately approved execution path. Snapshot process budgets are not provider-enforced or account-wide caps. Check the official [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before live execution. The hosted six-tool OAuth MCP was not exercised.

This original example follows the repository's MIT license; the A2A SDK retains its own license. Code and documentation were prepared with AI assistance for the authorized publisher, with claims limited to the recorded installation, protocol and CLI checks.
