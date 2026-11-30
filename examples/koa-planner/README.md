# Koa 3 request context across a local MCP planning call

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

An MIT example for Koa developers who want to inspect a social-data API request before deciding whether to execute it. This is a local JSON planning service, not an API proxy, hosted MCP endpoint, or official Koa integration package. AI assistance was used to develop and test this example.

The framework-specific part is `new Koa({ asyncLocalStorage: true })`: an internal service resolves `app.currentContext` without accepting `ctx` as an argument, awaits a genuine stdio MCP client, then verifies the same request context survived. Each accepted request owns a separate MCP client; `finally` closes it before that request's result is returned. This does not serialize different HTTP requests or implement a shared budget.

## Install

Prerequisites: Node 22+ and npm. Recorded checks used Node **22.22.3**, macOS arm64, Koa **3.3.0**, `@koa/bodyparser` **6.1.0**, and `@modelcontextprotocol/client` **2.4.0**. Node 20, other operating systems, and other dependency versions were not tested here. Use an isolated project; do not put a real API key in this planner.

The adapter is installed from the actual GitHub **development prerelease** below. This is not an npm registry publication. Framework dependencies use the official npm registry; setup downloads are network activity, separate from API data execution.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/koa-planner
TASK_DIR="$(mktemp -d)"
touch "$TASK_DIR/user.npmrc" "$TASK_DIR/global.npmrc"
export NPM_CONFIG_USERCONFIG="$TASK_DIR/user.npmrc"
export NPM_CONFIG_GLOBALCONFIG="$TASK_DIR/global.npmrc"
export NPM_CONFIG_CACHE="$TASK_DIR/cache"
export NPM_CONFIG_REGISTRY=https://registry.npmjs.org/
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$TASK_DIR/adapter"
npm install --prefix "$MCP_PREFIX" --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
export SMS_MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
node verify.mjs
node server.mjs
```

The archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. The recorded test reused a previously installed adapter whose **13 archive files** were matched byte for byte; it did not repeat a clean adapter dependency installation. Koa dependencies were freshly installed in this isolated example with scripts disabled and official lock integrity checked.

## Use

Open `http://127.0.0.1:3000/` for the website/documentation links. In another terminal:

```sh
curl --fail-with-body http://127.0.0.1:3000/plan \
  -H 'Content-Type: application/json' \
  -d '{"action":"search","query":"tiktok"}'
curl --fail-with-body http://127.0.0.1:3000/plan \
  -H 'Content-Type: application/json' \
  -d '{"action":"inspect","operation_id":"tiktok_profile"}'
curl --fail-with-body http://127.0.0.1:3000/plan \
  -H 'Content-Type: application/json' \
  -d '{"action":"preview","operation_id":"tiktok_profile","parameters":{"handle":"synthetic_example"}}'
```

The handle is synthetic input, not a collected user or live API response. Responses include `request_id` (also in `X-Request-ID`), `provider_data_request_sent: false`, and the underlying planning result. Preview data has `request_sent: false`; its generated URL/cURL text is a plan and is never fetched by this service. Request IDs are process-local counters, not authentication credentials or globally unique tracing IDs.

## Tools, errors, and costs

The fixed local adapter discovers four tools: `search_operations`, `inspect_operation`, `preview_request`, and `execute_request`. This HTTP example allows only the first three. Every child explicitly receives an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false`, and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. There is no execution route.

Koa middleware catches errors and returns a generic response rather than echoing input or exception details. JSON-only input is limited to 8 KiB. Invalid JSON, unexpected fields, missing operation ID, non-finite/deep values and non-object parameters fail before starting another MCP process. HTTP statuses: 400 local shape/JSON rejection, 413 oversized body, 415 wrong media type, 422 adapter planning rejection, 404 unknown route, 405 wrong method, 500 unexpected local failure. Body parsing is provided by the real `@koa/bodyparser` middleware, not a mock.

The bundled **197-operation** catalog is the fixed `2026-11-23.2` snapshot; TikTok search returns 28 entries in that snapshot. Price estimates are historical metadata, not a current quote, balance reservation, or billing cap. Current official schemas may add optional `x-price-version` and response-code details without changing the snapshot label. Read the current [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before any separately authorized execution. Real SocialMediaScraper data requires your own API key, prepaid credits and applicable operation charges. Free source installation and offline preview do **not** mean free data access.

## Recorded validation and limits

`runtime-validation.json` records **21 real loopback HTTP requests**, eight actual MCP clients started and closed, and three simultaneous preview requests retaining distinct matching Koa contexts across `await`. Twelve local invalid/unsupported requests started no additional clients. Child test guards recorded zero network attempts; the HTTP test observed four loopback socket connections and zero attempted external connections. `app.currentContext` was absent outside a request. The exported server factory was exercised; the standalone CLI entry was not separately checked.

An initial prepublication test omitted the MCP preview idempotency key and returned HTTP 500. The example now supplies a synthetic request-scoped key and handles non-JSON MCP error content safely; the final suite passed. This is not a security audit. No load, crash, disconnected-client cancellation, distributed budget, hosted OAuth, model, or paid data execution was tested. The server binds loopback only and has no user authentication or deployment hardening. Do not expose it publicly as written. Koa's context isolation does not cancel a running child on HTTP disconnect.

Upstream API references: [Koa application/currentContext](https://koajs.com/#application) and [bodyparser](https://github.com/koajs/bodyparser).
