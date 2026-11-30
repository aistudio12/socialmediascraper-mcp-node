# Shiny Core: local social-research request planner

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT Shiny for Python example for inspecting social-media API schemas and planning synthetic requests before a separately authorized paid integration. Real Shiny reactive effects call a genuine local Node MCP subprocess. No LLM, customer API key, data-execution control or public hosting is included. **This is a local Python/Node app, not a browser-only Shinylive app.**

## Install and run

Recorded environment: Python3.13.5/macOS arm64, Shiny1.9.0, MCP2.3.0 and Node22.22.3. The adapter declares Node>=20; Node20 and other operating systems were not directly tested. The lock records exact compatible Mac arm64/Python3.13 wheels. On another platform, resolve requirements.in for that platform instead of assuming these binary hashes apply.

From this example directory in a repository checkout:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
.venv/bin/python planning_app.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs" --port 8769
```

Open `http://127.0.0.1:8769/` and stop with Ctrl+C. This public launcher was the code used by the instrumented validation server; Uvicorn binds only loopback, with reload/access logs off. No public tunnel, cloud instance or global MCP configuration is created. Installation/setup downloads dependencies. The subsequent request-planning path needs no provider Internet connection.

The existing GitHub development archive has SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is not an npm registry publication. Validation reused a previously installed adapter whose13 archive files matched byte-for-byte; it does not establish a fresh dependency install on another computer.

## Use the workbench

1. Click **Search catalog** with an empty query for the fixed197-operation total, or `tiktok` for28 matching operations. Results show up to the requested limit.
2. Click **Inspect operation** with `tiktok_profile` and read the input schema/required alternatives.
3. Click **Preview only** with the explicitly synthetic `{"handle":"synthetic_example"}`. The returned planned URL/estimate has `request_sent:false`; no real profile is fetched.

The official website, docs and pricing are clickable anchors at the top. Do not treat a planned `/v1/` URL inside JSON as a documentation landing page or evidence of an executed API request.

## Shiny mechanics

Three async `@reactive.effect` handlers are gated with `@reactive.event` action buttons. Editing a text field alone does not make a tool call. A session-local `reactive.Value` carries loading/result/error text into `@render.text`, paired with `ui.output_text(..., container=ui.tags.pre)`. Result text is rendered as text, not executable HTML.

A session-local asyncio lock serializes planning actions. Each allowed action initializes a real stdio client, checks the four-tool contract, invokes one of three allowed planning tools and closes the session before displaying the response. This is simple per-action ownership; it is not a persistent connection pool or a load/concurrency benchmark. Unexpected transport errors produce a generic message with no raw submitted input or exception details. No retries are attempted.

Malformed/nonfinite JSON or arrays are rejected locally. Preview accepts only an object up to8192 encoded bytes. Query length<=200, integer result limit1–25 and operation ID1–100 characters are application checks after Shiny receives inputs; these are not a transport/body-size guarantee. Unknown operation IDs and schema-specific unknown keys reach the genuine MCP and return `ok:false`, without data execution. Input errors replace earlier successful results so stale output cannot appear newly successful.

## What was actually tested

A real browser connected to a genuine Shiny/Uvicorn WebSocket session, mounted the native inputs, filled fields and clicked the three action buttons. It verified full catalog197, filtered catalog28, `tiktok_profile` inspection, synthetic preview with `request_sent:false`, unknown nested parameter rejection and unknown operation rejection. Invalid JSON and out-of-range limit were rejected by the UI handlers without additional MCP sessions.

The final run started and closed six genuine MCP sessions. A Python outgoing-socket guard recorded0 attempts; each of six Node guards recorded0. All observed browser assets used the loopback origin. Browser-to-loopback HTTP/WebSocket traffic occurred normally. Server shutdown completed with exit0 after one Ctrl+C. Model/provider/paid data requests=0. A preliminary one-action smoke exposed deprecated output_text_verbatim usage; before the final run it was replaced with the current output_text/render.text API and an explicit page title.

This is local-browser validation, not a hosted Shiny app, Shinylive test, production deployment, comprehensive security audit or multi-user/load/cancellation test. Shiny is installed with its standard dependencies, including shinychat, but no Chat UI, model, provider key or model invocation is used.

## Authentication, fees and limits

The local MCP advertises four tools; the app allowlists only `search_operations`, `inspect_operation` and `preview_request`. Every child receives an empty API key, paid requests false and process budget0. `execute_request` cannot be selected by this UI. The separate hosted MCP's six documented tools/OAuth were not tested.

The197-operation catalog labelled `2026-11-23.2` and its price version are historical snapshots, not current-price or availability guarantees. Matching live schema labels does not establish parity: optional headers and response codes may differ. Estimates and process-local budgets are not provider-enforced account-wide billing caps. There is no automatic pagination, retry or top-up.

**Free MIT source, installation and local planning do not include free social data.** Live data calls require the customer's own account/key, prepaid credits and per-operation charges. Consult the linked official docs/pricing before implementing a separate paid execution flow.

Use synthetic inputs and trusted local executables. There is no authentication, TLS, CSRF policy, rate limiting or multi-user isolation; do not expose this demo to an untrusted network. Do not enter customer secrets or private data. The original example retains this repository's MIT license; Shiny/MCP and dependencies keep their own licenses. No Posit/Shiny endorsement or marketplace approval is claimed.
