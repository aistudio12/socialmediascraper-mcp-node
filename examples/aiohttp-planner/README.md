# aiohttp: one task-owned MCP session across real HTTP requests

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT example for developers building social-research request planners. It uses actual `aiohttp.web` routes, `AppKey`, `cleanup_ctx`, a bounded asyncio queue and the official Python MCP client. It discovers operation metadata, inspects schemas and previews synthetic requests without fetching social data or using an LLM.

## Install and run

Tested: aiohttp3.14.5, MCP2.3.0, CPython3.13.5, Node22.22.3, macOS arm64. The hash lock records that environment's compatible wheels; other platforms/Python versions may need a separately resolved lock. Node20 and other operating systems were not tested.

From this directory in a checkout:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.lock
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
.venv/bin/python verify_aiohttp.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
.venv/bin/python planning_app.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs" --port 8772
```

Open `http://127.0.0.1:8772/`. Stop normally with Ctrl+C. Setup downloads software; subsequent guarded planning needs no provider Internet access. The optional Node guard blocks outgoing sockets; it is a test aid, not an OS sandbox.

The development archive SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is a GitHub development distribution, not an npm registry publication. Recorded tests reused an installed adapter matching all13 archive files. This example's35 locked Python dependencies were genuinely installed in an isolated environment, with no new wheel downloads because verified task caches were available. Do not interpret cache reuse as a fresh empty-machine installation.

## Why the lifecycle matters

`cleanup_ctx` starts a broker and awaits its readiness, then awaits its close on application cleanup. One dedicated owner Task enters **and exits** both `stdio_client` and `ClientSession`, avoiding crossing task boundaries during Anyio context teardown. HTTP handlers submit jobs to a queue of16 and await a Future. The owner serializes MCP calls. Three simultaneous HTTP previews therefore share one connection rather than opening three subprocesses. A full queue returns503; overload behavior itself was not tested.

| HTTP route | Input and output |
| --- | --- |
| GET `/` | HTML with clickable official website/docs/pricing. No tool call; application startup has already initialized MCP. |
| GET `/catalog?query=tiktok&limit=5` | Local operation metadata, not social records. Defaults empty query/limit5; limit1–25, query at most200 characters. |
| GET `/operation?operation_id=tiktok_profile` | Actual local operation schema. |
| POST `/preview` | JSON containing only `operation_id` and a `parameters` object. Returns a planned request, `request_sent:false`. |

Synthetic body: `{"operation_id":"tiktok_profile","parameters":{"handle":"synthetic_example"}}`. No real handle is queried. Operation-specific validation remains the MCP's responsibility: an invented nested parameter or unknown operation yields an actual MCP error with HTTP422. Duplicate/unknown query fields, malformed/non-finite JSON and generic input-shape errors are rejected locally. Error responses avoid echoing submitted values. Body size is8192 bytes, including unknown-length streamed bodies. No execution route exists.

## Recorded checks and limits

The real test bound `web.TCPSite` to an ephemeral loopback port, then made **20 actual HTTP requests** with `aiohttp.ClientSession`. Catalog total197, `tiktok` total28, schema inspection, valid preview and genuine nested/unknown-operation errors passed. Three concurrent HTTP previews all returned `request_sent:false`.

One persistent MCP context started and closed once; nine genuine tool calls were serialized with maximum parallelism1. Python made three intentional loopback socket connections and zero external socket attempts; the single Node child guard recorded0. Runner cleanup completed without cross-task/unclosed-context warnings. Model/provider/paid calls=0.

Ten rejected HTTP requests returned `[400,400,400,400,404,400,400,400,415,413]`: limit26, duplicate limit, unknown query key, missing operation ID, missing execution route, malformed JSON, array parameters, non-finite number, unsupported content type and oversized two-chunk input with no Content-Length. These caused no extra MCP call.

The public standalone `__main__` path was separately run under an observer of the original `web.run_app`: the native browser displayed its actual loopback homepage and official anchors, then normal Ctrl+C exited0. That separate run started/closed one additional context with **zero tool calls**, Python outgoing0 and its own Node guard0. Those counters are separate from the HTTP suite.

Client disconnects, subprocess crashes, shutdown failures, queue saturation, load, slow uploads and request deadlines were not tested. This is a local example, without production authentication, TLS, CSRF controls, rate limiting or multi-user isolation. Do not expose it as a public service. It is not an aiohttp endorsement or marketplace integration approval.

## Authentication, billing and snapshot boundaries

Every subprocess receives an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and process budget0. The adapter advertises four local tools; HTTP handlers allowlist only `search_operations`, `inspect_operation` and `preview_request`. Hosted MCP's six documented tools/OAuth were not exercised. No retries, pagination or credit top-up occur.

The197-operation catalog labelled `2026-11-23.2` is a historical snapshot. The current website schema may share its label while differing in optional `x-price-version` headers and response codes. Estimates/process-local budgets are neither live quotes nor provider-enforced/account-wide spending caps. Planned `/v1/` URLs are metadata, not tested API executions or website landing pages.

**Free MIT source, installation and local planning do not include free API data.** Actual data execution requires the customer's own SocialMediaScraper credentials, prepaid credits and per-operation charges. Check the linked current official documentation/pricing before a separately authorized live flow. This example retains the repository MIT license; dependencies retain their licenses.
