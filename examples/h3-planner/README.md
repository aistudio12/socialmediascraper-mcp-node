# H3 v2: native request validation over local MCP planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT H3 v2 source example for developers building a social-research API workflow. Native H3 query/body validation and Request/Response dispatch feed a genuine local MCP stdio client for catalog discovery, schema inspection and synthetic previews. It uses no LLM or customer key. It is public source, while `private:true` prevents npm publication. No HTTP listener or hosted endpoint is supplied or claimed by this example.

## Install and run the real checks

Recorded environment: H3 2.0.8, Zod4.6.7, official MCP client2.4.0 and Node22.22.3/macOS arm64. H3 declares Node>=20.19.0; that is this example's minimum declaration, not a Node20 test claim. Other operating systems, runtimes and TypeScript inference were not tested.

From this example directory in a repository checkout:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node --test verify_h3.test.mjs
```

The test creates the real H3 app and dispatches actual `Request` objects through `app.request`/`app.fetch`; these helpers do not open a network listener. Genuine local MCP initialize/listTools/callTool/close exchanges occur. The test is executable source rather than a mocked-client example. Setup downloads packages; request planning does not need provider Internet access.

The existing GitHub development archive has SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is not an npm registry publication. Runtime validation reused an installed adapter matching all13 archive files, not a fresh adapter dependency installation. This example's own16 locked dependencies were installed in a task directory with scripts disabled and official version/integrity checks.

## Native H3 boundaries

`createPlanningApp({node,cli,guard})` returns a real H3 app and diagnostic session counts. The trusted local executable path comes from host setup, never from request parameters. The app exposes only:

| Route | Behavior |
| --- | --- |
| GET `/` | Small HTML introduction with clickable website/docs/pricing links; no MCP call. |
| GET `/catalog?query=tiktok&limit=5` | `getValidatedQuery` with a strict Standard-Schema-compatible Zod schema. Searches local operation metadata, not social data. Missing query/limit default to empty/5. |
| GET `/operation?operation_id=tiktok_profile` | Native validated query then genuine schema inspection. |
| POST `/preview` | Requires application/json, applies native `assertBodySize(event,8192)`, then `readValidatedBody(event,Preview)` before a genuine synthetic preview. |

The query schema deliberately transforms a validated numeric query string to a number, because URL query inputs are strings. Body operation ID/parameter-object shapes remain strict. Duplicate query values, unknown string keys, invalid limits, empty operation IDs and arrays in place of parameter objects are rejected before another MCP call. `z.json()` disallows non-JSON values; operation-specific constraints remain the MCP's responsibility.

A clearly synthetic preview body is `{"operation_id":"tiktok_profile","parameters":{"handle":"synthetic_example"}}`. Success contains a planned request and `request_sent:false`; no real profile is fetched. An invented nested parameter passes the generic object shape but receives the actual MCP schema error with HTTP422. Unknown operation similarly returns422. Local input errors return generic messages rather than submitted values or raw exception details; debug output is disabled. There is no generic execution route.

## Actual recorded validation

The real app returned catalog total197, filtered `tiktok` total28, operation inspection and successful synthetic preview. The two operation-level error cases were genuine MCP responses. Six sessions started and closed. The Node test process attempted0 outgoing socket connections; all six child guards recorded0. Model/provider/paid data calls=0.

Nine independent rejection requests returned `[400,400,400,400,415,400,400,404,413]`: limit26, duplicate limit, unknown query key, missing operation ID, unsupported content type, malformed JSON, array parameters, missing execution route and oversized body. They caused no additional MCP session. The overflow test used a real Request backed by a two-chunk ReadableStream with no Content-Length; H3's native size enforcement rejected it as413 while the body was consumed.

This establishes in-process H3 Request/Response dispatch and actual local MCP protocol use. No real HTTP listener, browser client, Nitro/Nuxt integration, Workers/Bun/Deno deployment, load behavior or streaming API-data service was tested. The unknown-length input-stream test is body-limit evidence, not a claim that SocialMediaScraper data is streamed or fetched.

## Authentication, costs and scope

Each accepted route action owns one MCP session and closes it before returning. Every subprocess gets an empty key, paid execution false and process budget0. The adapter advertises four local tools, while this app allowlists only `search_operations`, `inspect_operation` and `preview_request`. The separate hosted MCP's six documented tools/OAuth were not exercised. There is no automatic retry, pagination or top-up.

The197-operation catalog labelled `2026-11-23.2` and price version are historical snapshots. Matching live schema labels does not establish parity: optional headers and response codes can differ. Estimates/process-local budgets are not live quotes or provider-enforced/account-wide billing caps. Planned `/v1/` URLs inside results are metadata, not proof of API execution or documentation landing pages.

**Free MIT source/install/local planning does not include free social data.** Live calls require the customer's own SocialMediaScraper credentials, prepaid credits and per-operation charges. Use the linked official docs/pricing before a separately authorized paid execution flow.

Use synthetic input and trusted executable paths. This is not a ready public service: no production authentication, TLS, CSRF policy, rate limiting, slow-upload/deadline protection or multi-user isolation is implemented. An8192-byte body limit is not protection from all denial-of-service conditions. Original example code retains this repository's MIT license; H3/Zod/MCP dependencies keep their licenses. No H3 endorsement or marketplace approval is claimed.
