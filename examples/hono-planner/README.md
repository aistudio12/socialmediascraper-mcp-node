# Hono: Node-only offline MCP request planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT Hono example for developers exploring a social-data API before integrating real paid requests. Native Hono routing, `validator`, `bodyLimit` and Request/Response handling wrap three actual local MCP planning tools. There is no model or customer key. **This adapter is Node-only:** spawning a local stdio process is not supported on Cloudflare Workers or similar edge runtimes just because Hono itself runs there.

## Install and verify

Node>=20 is declared; Node22.22.3 on macOS arm64 was actually tested. Node20, Bun, Deno, Workers and other operating systems were not tested. This public source example sets `private:true` in its package manifest to prevent npm publication.

From this directory in a checkout of the repository:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node --test verify_hono.test.mjs
```

The package lock pins Hono4.13.23 and official `@modelcontextprotocol/client`2.4.0 with registry integrity hashes (14 resolved packages). Installation ran with ignore-scripts, no audit/funding requests, a task-private cache and explicitly empty user/global npm configs; it used no account token or global configuration. Setup downloads dependencies. The actual planning tests were offline.

The MCP is installed from a real GitHub development-release tarball, SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`, not an npm registry publication. Recorded tests reused an existing installed adapter matching all13 files in this immutable archive; they do not claim a fresh MCP dependency installation.

## Native API and lifetime

```js
import { createPlanner } from './planning_app.mjs';

const { app, stats } = createPlanner({
  node: process.execPath,
  cli: process.env.SMS_MCP_ENTRY,
  // Optional local verification guard, supplied explicitly by the test.
});
const response = await app.request('/catalog?query=tiktok&limit=2');
console.log(await response.json());
```

`app.request` runs the genuine Hono Request/Response pipeline in process without an HTTP listener. `app.fetch` can be wired into a separately designed Node server; that HTTP listener/deployment was not tested here. This example does not install an adapter or open a public endpoint.

- `GET /` returns HTML with clickable official website/docs/pricing anchors.
- `GET /catalog?query=tiktok&limit=2` searches bundled operation metadata.
- `GET /operation/tiktok_profile` inspects the exact bundled input schema and required-any-of fields.
- `POST /preview` accepts `Content-Type: application/json` and the synthetic object below.

```json
{"operation_id":"tiktok_profile","parameters":{"handle":"synthetic_example"}}
```

A successful preview returns `ok:true`, tool `preview_request`, `provider_data_request_sent:false`, and MCP `data.request_sent:false` alongside a planned URL and historical price-version estimate. The handle is deliberately synthetic; no real account is fetched. A planned `/v1/` URL is request metadata, not proof of an API call or a docs landing page.

Each accepted planning call opens a genuine initialized stdio session, verifies the four-tool contract, calls one of the three allowed tools, and closes it in `finally`. This is per-request ownership, not a persistent connection pool. Internal diagnostics count sessions and optional test-guard output; stderr is not returned to API callers.

## Hono-specific input boundaries

Native `validator('query', ...)` checks query length<=200 and integer limit1–25. The JSON route first runs native `bodyLimit` at8192 bytes, then checks JSON media type and native `validator('json', ...)`: operation ID1–100 characters, parameters object, and no additional top-level fields such as a customer key. Hono supplies parsing errors, while the application returns generic errors without echoing input.

Operation-specific parameter validation happens inside the MCP planner, not inside a fictional universal JSON schema. A wrong nested key and an unknown operation both return422 with `ok:false`, without data execution. Input failures return400, missing JSON media type415, an8193-byte body413, and the absent `/execute_request` route404. These cases were executed; the oversized in-process Request did not supply a Content-Length header. This is not a test of a reverse proxy, Node HTTP adapter or every transport's streaming behavior.

## Actual runtime checks

Native `app.request` exercised catalog197, filtered search, parameter-schema inspection, synthetic preview, invalid nested parameters and an unknown operation. Six MCP sessions initialized and closed, each verifying four tools. Eight rejection cases returned `[400,400,404,415,400,400,400,413]` without starting another MCP process. A parent socket guard recorded0 outgoing attempts; all six child Node guards recorded0. Model/provider/paid calls=0. No browser UI or HTTP listener is claimed.

Every MCP subprocess gets an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. Although the local adapter advertises four tools, this Hono app only calls search/inspect/preview. There is no execution endpoint, automatic retry, pagination or top-up.

## Fees and limits

The197-operation catalog labelled `2026-11-23.2` and price version are fixed historical snapshots. Matching a current schema label does not establish parity: optional headers and response codes can differ. Price estimates are not live quotes or server billing caps. Free code/install/local preview does not make API data requests free. Real API execution requires the customer's own valid SocialMediaScraper credentials and prepaid credits; check the [official docs](https://socialmediascraper.org/docs/) and [current pricing](https://socialmediascraper.org/pricing/) before implementing a separate paid flow. The hosted MCP's six documented tools/OAuth were not exercised.

Use synthetic data only. Authentication, TLS, authorization, rate limiting, untrusted executable-path selection, persistent sessions, production logging and deployment are outside this local example. Do not expose it as a public production API without designing those separate controls. No performance benchmark, framework endorsement or marketplace approval is claimed.

Original source is MIT under the repository LICENSE; Hono, MCP and other dependencies keep their own licenses.
