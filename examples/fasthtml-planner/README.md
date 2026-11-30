# FastHTML: a local request-planning workbench

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT example using native FastHTML routes and FT components to build a local, browser-operated planning workbench. Search a bundled catalog, inspect an operation schema, and preview synthetic inputs before building a paid API integration. The tool calls use a real MCP stdio subprocess; there is no model or customer key. This source example is not a deployed web service or a new FastHTML package.

## Install and run

Requires Python>=3.11 and Node>=20. Recorded validation: Python3.13.5, Node22.22.3, python-fasthtml0.15.1 and MCP2.3.0 on macOS arm64. Node20 and other operating systems were not directly tested here. The supplied wheel lock is the exact Mac arm64 / Python3.13 resolution; other platforms should resolve `requirements.in` for their own platform.

From this directory in a checkout of the repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
.venv/bin/python verify_fasthtml.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
.venv/bin/python planning_app.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs" --port 8767
```

Open `http://127.0.0.1:8767/`. The launcher binds only to loopback, disables reload and access logs, and does not create a public tunnel. Stop it with Ctrl+C. The development-tarball SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is an existing GitHub release installation, not an npm registry package. Install/setup downloads dependencies; the subsequent planner needs no provider network access. Recorded validation reused an already installed copy matching all13 files in that archive, not a newly installed npm dependency tree.

## How to use it

1. Enter a catalog query such as `tiktok` and click **Search catalog**. This searches local operation metadata, not social-platform data.
2. Leave the operation ID as `tiktok_profile` and click **Inspect operation**. Read `input_schema` and `required_any_of` before constructing parameters.
3. Use the clearly synthetic preview JSON `{"handle":"synthetic_example"}` and click **Preview only**. The result contains a planned request URL, snapshot estimate and `request_sent: false`.

These are ordinary browser GET/POST forms rendered with FT components. Default headers, htmx/htmx4, Surreal and session middleware are disabled: there are no CDN scripts/styles or session-key files. This deliberately tests plain HTML form submission, not HTMX partial swaps. FT text rendering escapes result JSON; a synthetic script-like string was checked as escaped text.

Each accepted planning action initializes a genuine MCP client, verifies its four-tool contract, calls one of three allowed local tools, then closes the session before rendering. It is simple per-action ownership, not a persistent multi-user connection pool. No generic tool proxy or execution button exists.

## Inputs and error behavior

Catalog query length<=200 and limit1–25; operation IDs1–100 characters. Preview accepts a finite JSON object up to8192 encoded bytes. Malformed JSON and arrays return a generic local error without echoing the malformed input. These are post-parsing application checks, not a transport/streaming-body cap. Native framework parameter conversion can return404 for a non-integer limit, as observed; this example does not promise every invalid input is400.

The JSON parser does not know operation-specific keys. Unknown parameters reach `preview_request` and yield `ok:false` without data access. An unknown operation similarly returns an MCP error. `/execute_request` is absent (404); GET `/preview` is405. No retry, pagination or top-up is performed. Do not enter real account details or secrets: catalog and operation fields are GET parameters, and the local example has no authentication, TLS, CSRF protection, rate limits or multi-user isolation. Do not expose it to an untrusted network.

## Actual validation

The real Starlette TestClient exercised FastHTML rendering, three forms, catalog197, filtered search, schema inspection, synthetic preview, invalid nested parameters and an unknown operation: six MCP sessions started and closed. Six HTTP rejection cases returned `[400,404,400,400,404,405]` without another MCP session. Python socket attempts=0; six Node guards recorded0 outgoing attempts; FT output escaping and absence of script/stylesheet tags passed.

A separate genuine Uvicorn listener bound `127.0.0.1:8767`. A real browser filled the query and clicked all three buttons. Those three additional MCP sessions closed; the returned preview had `request_sent:false`; the rendered page had no external asset tags and a real clickable website link. Server shutdown completed normally. The Python guard recorded0 outbound connections and all three Node guards recorded0. This was local browser validation, not deployment, load testing or an audit of a public server. Model/provider/paid calls=0 throughout.

## Fees, snapshots and limits

The underlying local MCP advertises four tools, including an execution tool disabled by default. This app allows only `search_operations`, `inspect_operation` and `preview_request`; every process gets an empty key, paid requests false and process budget0. The separate hosted MCP has six documented tools/OAuth and was not exercised.

The197-operation catalog labelled `2026-11-23.2` and price version are historical snapshots. A planned `/v1/` URL is request metadata, not a clickable documentation destination or proof of API execution. Estimates are not live quotes or billing caps. Matching a current schema label does not establish parity: optional headers and response codes can differ. Free installation and local previews do not mean free social data. Actual data requests need the customer's own SocialMediaScraper credentials and prepaid credits; read the [official docs](https://socialmediascraper.org/docs/) and [current pricing](https://socialmediascraper.org/pricing/) before implementing a separate paid flow.

Original example code is MIT under this repository's LICENSE. FastHTML, MCP and other dependencies retain their own licenses. No framework endorsement or marketplace approval is claimed.
