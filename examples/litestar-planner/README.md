# Litestar DI and lifespan ownership of an offline MCP planning session

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example uses **native Litestar dependency injection and an ASGI lifespan context manager** to own one genuine MCP stdio session per application lifespan. A JSON planning endpoint selects search, input-schema inspection or request preview against the fixed local SocialMediaScraper Node adapter. It has no execution route or model client and was not deployed to the official website or any cloud service.

## Recorded versions and installation

Actually checked: **Litestar 2.25.0, MCP 2.3.0, Pydantic 2.14.4 and Uvicorn 0.55.0**, on **CPython 3.13.5/macOS arm64 and Node 22.22.3**. The 45-package SHA-256 wheel lock selects that Python/platform combination. It is not a universal Linux/Windows lock; other installs and versions were not tested. `requirements.in` lists direct pins for separate environment resolution.

Download these six example files into a dedicated folder. With Python and Node already installed:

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
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_litestar.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The exact Node archive is a **GitHub development release v0.1.1**, not an npm registry publication. Archive metadata says 0.1.1; its unchanged runtime reports 0.1.0. These source example files were added separately and are not inside that immutable archive.

The recorded installation created a fresh private Python environment, checked all 45 official wheel hashes, reused 38 task-cache wheels and downloaded seven (3,021,122 bytes). `pip check` passed; the task footprint was about 61MB. The Node adapter was reused from its existing isolated installation after all 13 package files matched the public archive's verified contents byte-for-byte. This is not a claim of a fresh Node dependency installation in this experiment. Setup downloads are separate from runtime network counts.

## Litestar-specific structure

`planning_app.py` builds a native `Litestar` app with:

- A lifespan async context manager owning `stdio_client` and `ClientSession`, initialized once and closed on shutdown.
- `Provide(get_planner)` and `NamedDependency[Planner]` resolving that same session-backed planner through Litestar's dependency injection.
- An `asyncio.Lock` serializing allowed calls on the shared MCP session.
- A Pydantic discriminated union with `extra='forbid'` and `strict=True`, plus a native 16,384-byte request-body limit. Invalid envelope errors are generic rather than echoing supplied input.
- `GET /health` and `POST /plan`. OpenAPI generation is disabled in this small example; no extra schema or interactive documentation endpoint is claimed.

To start the provided standalone entry point:

```sh
.venv/bin/python planning_app.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs" --port 8767
```

The verifier exercised the actual app factory with native `AsyncTestClient` and a real loopback Uvicorn server; the separate argparse CLI was not independently launched. Bind locally as provided. Production authentication, deployment and other ASGI servers/workers were not tested.

Example JSON message to `POST http://127.0.0.1:8767/plan`, using `Content-Type: application/json`:

```json
{"action":"preview","operation_id":"tiktok_profile","parameters":{"handle":"example_creator"},"idempotency_key":"litestar-synthetic-001"}
```

`example_creator` is synthetic; no profile is fetched. The observed result contains `ok:true`, `provider_data_request_sent:false` and MCP data with `request_sent:false`. The other shapes are `{"action":"search","limit":1}` and `{"action":"inspect","operation_id":"tiktok_profile"}`. Search returns the bundled catalog total of 197; inspect exposes the actual `handle` schema.

## Actual checks and error boundaries

The successful run used real framework clients, real session ownership and the real local MCP process, without mocking responses:

| Case | Observed behavior |
| --- | --- |
| Search / inspect / synthetic preview | HTTP200, catalog197 / actual schema / `request_sent:false` |
| Nested unknown operation parameter | Downstream MCP error mapped to HTTP422 |
| Extra top-level synthetic credential | HTTP400 without echoing the synthetic value |
| Unknown execution action, numeric string limit, malformed JSON | HTTP400, no extra MCP call |
| Declared 17,000-byte body | Native HTTP413 |
| `text/plain` content | HTTP415 |
| `POST /execute` | HTTP404; no route |
| Three concurrent planning requests | All HTTP200; maximum one MCP call in flight |
| Shutdown | Both tested ASGI lifespans closed their stdio contexts |

Native dependency resolution occurred 13 times in the ASGI-client run, while one MCP session was shared. Seven planning calls were forwarded in that run, including one intentionally invalid preview. A second real Uvicorn HTTP run returned statuses `[200,200,200,422,404]` and forwarded three planning calls. Exactly two MCP processes exited with network-guard count zero. Python observed **one intentional loopback connection and zero external socket attempts**. No execution tool, model, provider or paid data call ran.

These checks cover the declared-body limit, not every streaming/proxy body-limit case. The cooperative runtime deadline is 90 seconds, excluding installation; it is not a production resource guarantee. A lock serializes calls only within each application instance, not across multiple workers.

## Authentication, cost and limits

The endpoint accepts no customer-key field and selects only three planning tools. Each independently launched adapter receives execution `false`, process budget `0` and an empty key. The raw MCP adapter separately advertises `execute_request`; a tool filter or this HTTP route is not authorization for it. The optional socket guards are verification aids, not a general sandbox.

The catalog is a historical 197-operation snapshot labeled `2026-11-23.2`, not current availability, billing or data-quality proof. Installing MIT source and validating/previewing locally is free. Real SocialMediaScraper data requires **the customer's own API key, prepaid credits and current per-operation fees** through a separately authorized execution path. Snapshot process budgets are not provider-enforced account-wide caps. Consult the official [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before live execution.

Hosted six-tool OAuth, paid queries, desktop/model-selected tool workflows, production authentication and other platforms were not tested. This is an independent original source example rather than a Litestar package, certification or endorsement. Prepared with AI assistance for the authorized publisher; existing source/catalog/release licenses and runtime remain unchanged.
