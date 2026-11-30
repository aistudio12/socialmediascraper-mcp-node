# Svelte SSR: a local API request-planning workbench

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT **Svelte5 server-rendered** example for social-research developers. Search bundled operation metadata, inspect an API schema and preview synthetic request parameters through a genuine local MCP subprocess. This is an actual compiled Svelte component, using `svelte/compiler` and `svelte/server`, served through plain HTML forms. It has no client hydration bundle, LLM, customer-key input or data-execution control. It is public source, while `private:true` prevents accidental npm publication.

## Install and run

Recorded environment: Svelte5.59.2, official MCP client2.4.0 and Node22.22.3/macOS arm64. This example declares Node>=20; Node20 and other operating systems were not directly tested. From this example directory in a repository checkout:

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" SMS_MCP_GUARD="$PWD/deny_network.mjs" node server.mjs
```

Open `http://127.0.0.1:8770/`, then stop with Ctrl+C. Build compiles `App.svelte` to `dist/App.mjs`; generated files/dependencies are not committed. No Vite, SvelteKit, browser compiler, CDN or cloud project is required. The listener binds only loopback. Setup downloads packages; planning does not require provider Internet access.

The existing GitHub development-tarball SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is not an npm registry publication. Runtime validation reused an installed adapter matching all13 archive files, not a freshly installed dependency tree. This example's own32 locked dependencies were installed in isolation with scripts off and official registry integrity/version checks.

## Workflow and Svelte boundary

1. **Search catalog** with an empty query returns the fixed197-operation total. `tiktok` matches28, with at most the requested number shown.
2. **Inspect operation** on `tiktok_profile` reveals its input schema and required alternatives.
3. **Preview only** with clearly synthetic `{"handle":"synthetic_example"}` returns a planned URL and historical estimate with `request_sent:false`. No real profile is fetched.

`App.svelte` receives the result via `$props()` and renders it with normal text interpolation in `<pre>`, never `{@html}`. The compiler runs with `generate:'server'`; each request uses genuine `render(App, {props})` output/body/head. Ordinary GET/POST forms reload the page: client reactivity, hydration, streaming, SvelteKit actions and browser-side runes were not exercised. The official website, docs and prices are visible clickable anchors in the component.

The Node backend owns one initialize/listTools/callTool/close cycle per accepted action and allows only three planning tools. It checks the fixed four-tool contract and never accepts an arbitrary executable/tool name from a request. Each process gets an empty customer key, paid execution false and process budget0. The execution tool cannot be selected by this app.

## Inputs and errors

Catalog query length<=200 and integer limit1–25; operation ID1–100 characters. Duplicate/unrecognized form/query fields are rejected. Preview requires `application/x-www-form-urlencoded`, a finite JSON object and up to8192 encoded JSON bytes; the backend consumes at most16384 bytes into its form buffer, then drains/discards an oversized body and returns413. This is a buffering limit, not a guarantee against a slow/large upload.

Malformed JSON, arrays, nonfinite numbers and invalid limits return generic400; unsupported preview content type415; absent routes including `/execute_request`404; MCP schema/unknown-operation errors422. Submitted malformed input and raw transport exceptions are not echoed. Error pages replace prior results, so stale success cannot look newly successful. No retry, pagination or top-up is performed.

## Actual validation

The compiler completed with zero warnings. A server-rendered synthetic HTML-looking string was escaped, with no raw script sink. A real browser operated the local listener: catalog197, filtered28, schema inspection, synthetic preview, nested-parameter rejection and unknown-operation rejection. Six genuine MCP sessions started and closed. The Node parent guard recorded0 outgoing connections, and all six child guards recorded0. The page contained0 scripts and no loaded resource entries; browser-to-loopback HTTP form requests occurred normally.

A separate seven-request loopback HTTP check returned `[400,400,404,415,400,400,413]` for limit26, duplicate limit, missing execution route, unsupported content type, JSON array, nonfinite numeric value and oversized form. These rejections caused no additional MCP sessions. Model/provider/paid calls=0. The instrumented server using the public factory shut down with exit0 after one Ctrl+C. The standalone CLI branch was not independently executed in that run.

This is a working local source example, not a hosted app, browser-only sandbox, production deployment, general security audit or load/cancellation test. Do not expose it publicly: there is no authentication, TLS, CSRF policy, rate limiting or multi-user isolation. GET input fields appear in URLs. Use synthetic values and trusted executable paths; never enter secrets.

## Fees and snapshot limits

The fixed197-operation catalog labelled `2026-11-23.2` and price version are historical snapshots. Matching a live schema label does not establish parity: optional headers and response codes can differ. Estimates are not current quotes or provider-enforced/account-wide billing caps. A planned `/v1/` URL inside JSON is metadata, not proof of API execution or a documentation landing page. The separate hosted MCP's six documented tools/OAuth were not tested.

**Free MIT source/install/local previews do not include free social data.** Live calls require the customer's own SocialMediaScraper account/key, prepaid credits and current per-operation charges. Read the linked official docs/pricing before implementing a separate paid flow. Original example code retains this repository's MIT license; Svelte/MCP and dependencies keep their own licenses. No Svelte endorsement or marketplace approval is claimed.
