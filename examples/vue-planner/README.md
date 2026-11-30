# Vue 3: a locally runnable MCP planning workbench

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT Vue3 example for developers exploring a social-data API before integrating real paid requests. A genuine Composition API UI searches bundled operation metadata, inspects an input schema and previews synthetic parameters through a local Node backend and actual stdio MCP. No LLM or customer key is used. This is public source; `private:true` in its npm manifest prevents package publication rather than making the source private.

## Install and start

Node>=20 is declared by the example; the recorded environment was Node22.22.3 on macOS arm64 and Vue3.5.46. Node20 and other OSes were not directly tested. This example serves Vue's browser ESM build from the locked local dependency; it does not use Vite/create-vue or claim compatibility with their separate runtime requirements.

From this directory in a checkout of the repository:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" SMS_MCP_GUARD="$PWD/deny_network.mjs" node server.mjs
```

Open `http://127.0.0.1:8768/`. The public launcher binds only to loopback; Ctrl+C closes the listener and its HTTP connections. No public tunnel, cloud deployment, persistence, access logging or provider-key entry is included. The optional child socket guard is supplied explicitly above for offline verification.

The lock contains36 exact packages, including Vue3.5.46 and official MCP client2.4.0 with registry integrity hashes. Development installation used ignore-scripts, a task-private cache and explicitly empty user/global npm configs, without any account token or global changes. Setup needs dependency downloads; the subsequent workbench performs local planning. The MCP GitHub development tarball SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; this is not an npm registry publication. Recorded runtime validation reused an installed adapter matching all13 archive files, rather than claiming a fresh MCP dependency installation.

## Use the workbench

1. Leave the query empty and click **Search catalog** to see197 bundled operations. Type `tiktok` and search again to inspect the filtered metadata; the recorded snapshot returned28 operations.
2. Keep `tiktok_profile` as the operation ID and click **Inspect operation**. Read `input_schema` and `required_any_of` before constructing parameters.
3. Preview the explicitly synthetic object `{"handle":"synthetic_example"}`. The result contains a planned URL/price-version estimate and `request_sent:false`, without fetching a real account.
4. Try malformed JSON: the client reports an error, clears any prior successful result and sends no new preview request. A valid JSON object with `unknown_parameter` reaches the planner and produces a real operation-schema error instead.

The official website/docs/pricing are actual clickable anchors at the top of the page. A planned `/v1/` URL inside JSON is request metadata, not an executed request or a documentation landing page.

## Vue-specific implementation

`client.mjs` uses actual Vue `createApp`, `ref`, `computed`, `v-model`, event handlers, disabled button state and reactive result/error rendering. New requests clear previous results; invalid JSON also clears stale output. Results use normal escaped text interpolation, with no `v-html`. There is no iframe or separate frontend framework.

The server allowlists only the root HTML, the client module and `/vendor/vue.mjs`, serving the Vue browser build locally from `node_modules`. No CDN script/stylesheet is included. Browser resource entries observed during validation were all on the loopback origin. The page's official-site anchors can naturally navigate to the internet if the user clicks them; this is not a claim that the whole browser is disconnected.

Three local planning endpoints call real `search_operations`, `inspect_operation` and `preview_request` tools. Each accepted action initializes a genuine MCP client, checks the four-tool contract, calls one permitted tool and closes in `finally`. The backend validates query/operation lengths, JSON media type, top-level fields and an8192-byte preview-body bound; operation-specific nested keys remain the MCP planner's responsibility. The UI has no execution control or customer-key input. These validation branches are implemented; the recorded browser run tested the specific happy/error paths below, not every HTTP edge case.

## Recorded real browser validation

Vue3.5.46 mounted in a real browser. Native clicks exercised empty catalog197, filtered TikTok catalog28, operation-schema inspection, a successful synthetic preview and a rejected nested parameter object. The malformed-JSON action kept the browser's preview request count unchanged at1 and cleared the prior result. No external asset tags were present.

Five genuine MCP sessions started and closed. The Node application guard recorded0 outgoing attempts; all five child socket guards recorded0. Model/provider/paid calls=0. Browser-to-loopback HTTP requests did occur normally. The instrumented server shut down with exit0. A separate invocation of the public `server.mjs` CLI loaded and mounted Vue, made0 planning calls and exited0 after one Ctrl+C; its shutdown path explicitly closes browser-held connections. No further provider request tests were run.

This is local browser and CLI validation, not a publicly hosted site, performance benchmark, production authentication layer, keyboard-accessibility audit or a test of other browsers/operating systems. Mid-request cancellation, concurrent users, rate limits, durable recovery and public exposure are outside the verified scope.

## Fees and source snapshot

The fixed local MCP advertises four tools, including execution disabled by default; this backend only allows three planning tools. Every subprocess receives an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. There is no automatic retry, pagination or top-up. The separate six-tool hosted MCP/OAuth flow was not exercised.

The197-operation catalog labelled `2026-11-23.2` and price version are historical snapshots. A matching current schema label does not establish parity: optional headers and response codes can differ. Estimates are not live quotes or server billing caps. Free source, installation and local preview do not make real data requests free. Actual data access requires the customer's own valid SocialMediaScraper credentials and prepaid credits; consult the [official docs](https://socialmediascraper.org/docs/) and [current pricing](https://socialmediascraper.org/pricing/) before implementing a separate paid integration.

Use synthetic values only and trusted executable paths supplied by the local operator. The example is not designed as an untrusted public server. Original code remains MIT under the repository LICENSE; Vue, MCP and other dependencies retain their own licenses. No framework endorsement, marketplace listing or maintainer approval is claimed.
