# htmx HTML fragments over local MCP request planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT source example for developers building social-research request planners. Real htmx form submissions update one HTML result region. The Node server returns escaped HTML fragments after genuine local MCP calls; the browser receives no API key and never calls a social-data provider. This is an application example, not an htmx extension or an approved marketplace integration.

## Install and use

Recorded versions: htmx2.0.11, official MCP client2.4.0, Node22.22.3/macOS arm64. The package declares Node>=20; Node20, other browsers and other operating systems were not directly tested. htmx is served from the installed package on loopback, without a CDN or bundler.

From this directory in a repository checkout:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node verify_http.mjs
SMS_MCP_ENTRY="$MCP_ENTRY" SMS_MCP_GUARD="$PWD/deny_network.mjs" node server.mjs
```

Open `http://127.0.0.1:8773/`, then search, inspect or preview; Ctrl+C stops the local server. The executable path is trusted host configuration, never a form input. Setup downloads software; subsequent guarded planning requires no provider Internet connection. No model or LLM account is needed.

The GitHub development tarball SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is not an npm registry publication. Runtime verification reused an installed adapter only after all13 archive files matched. This example's14 locked dependencies were installed separately with lifecycle scripts disabled and official registry metadata/integrity checks; this is not an empty-machine adapter installation claim.

## htmx behavior and input/output

The forms use `hx-get`/`hx-post`, a shared `hx-target="#result"` and `hx-swap="innerHTML"`. `hx-sync="#planner:drop"` and `hx-disabled-elt="#planner button"` configure client-side request coordination. These are UI behavior, not a server concurrency or billing cap; rapid-click/drop behavior itself was not separately tested.

| Form | Actual server boundary |
| --- | --- |
| Search | GET `/fragment/catalog?query=tiktok`, fixed limit5. Empty query searches all local metadata; max query length200. |
| Inspect | GET `/fragment/operation?operation_id=tiktok_profile`, operation ID1–100 characters. |
| Preview | POST `/fragment/preview`, URL-encoded fields `operation_id` and `parameters` containing a JSON object. Body max8192 bytes. |

Synthetic parameters are `{"handle":"synthetic_example"}`. Preview returns a planned request with `request_sent:false`; the synthetic account is never fetched. Results are escaped inside a `pre`, not interpreted as arbitrary result HTML. A standalone escaping probe verifies a script-like value stays text.

Operation-specific validation belongs to the real MCP: an invented nested parameter and unknown operation return422. Generic malformed/non-finite JSON, arrays instead of parameter objects, duplicate/unknown fields, bad content type and oversized input are rejected before opening another MCP session. Error fragments avoid echoing submitted values. No execution endpoint exists.

By default htmx does not swap these error responses. The small `events.mjs` explicitly allows400/413/415/422 fragments in `htmx:beforeSwap`. `htmx:beforeRequest` clears the previous result before the next request; a failed preview therefore cannot leave an earlier successful plan visible. Connection errors clear the region without an automatic retry. These hooks were tested through actual browser submissions, not mocked htmx methods.

## Recorded validation

The real HTTP suite made18 loopback requests, including the local classic-script asset. It obtained catalog197, tiktok subset28, schema, successful synthetic preview, actual nested-parameter error and unknown-operation error. Six MCP sessions started/closed, one per accepted action; all six child guards counted0 outgoing socket attempts. Ten locally rejected requests did not create more sessions. HTML-escaping and content/body limits also passed.

A separate native-browser run performed seven htmx form submissions: six genuine MCP actions plus malformed-JSON rejection. The instrumented application process attempted0 outgoing socket connections; all six child guards counted0. The page stayed on the same URL, local assets were used, and all recorded resource URLs were loopback. An observer installed after the first search recorded six subsequent result-clear events and swaps with statuses `[200,200,200,422,422,400]`; no old result remained at each observed request start. Normal Ctrl+C exited0 and all six sessions had closed.

The first prepublication browser check caught an integration mistake: npm's entry point is an ES module, unsuitable for a classic defer script. Serving the installed sibling `htmx.min.js` fixed it. The final browser run verified `htmx.version===2.0.11`; the HTTP suite also checked the corrected asset. No source or post was published before that correction. The native test used the exported public server factory under a network guard; the separate `server.mjs` CLI branch was not independently exercised.

No model/provider/paid calls occurred. Client disconnects, high concurrency, synchronization races, load, slow-upload deadlines, production hosting and remote authenticated access were not tested. The local server has no production authentication, TLS, CSRF protection, rate limit or multi-user isolation. Do not expose it publicly. A body-size limit is not general denial-of-service protection.

## Authentication, pricing and snapshot limits

The backend permits only `search_operations`, `inspect_operation` and `preview_request`. The fixed adapter advertises four tools, but every child receives an empty API key, paid execution false and process budget0. Hosted MCP's six documented tools/OAuth were not exercised. No retries, pagination or top-up occur.

The197-operation `2026-11-23.2` catalog and price data are historical snapshots. Current website schemas may share that label while differing in optional `x-price-version` headers or response codes. Estimates/process-local budgets are not live quotes or provider-enforced/account-wide billing caps. Planned `/v1/` URLs are request metadata, not proof of live API execution or documentation landing pages.

**Free MIT code, installation and local planning do not include free social data.** Actual API execution requires the customer's own SocialMediaScraper account/key, prepaid credits and per-operation charges. Consult the current official docs/pricing linked above before a separately authorized live flow. Original example code retains this repository's MIT license; htmx and other dependencies retain their licenses.
