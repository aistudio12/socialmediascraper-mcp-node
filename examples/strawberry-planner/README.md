# Strawberry GraphQL: offline request planning over MCP

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT example for developers building GraphQL-backed research tools. Explore a bundled operation catalog, inspect an operation schema, and validate synthetic parameters before deciding whether to build a paid API integration. This example uses actual async Strawberry resolvers and an actual MCP stdio subprocess, without an LLM or an API key. It is a local Python example, not a deployed GraphQL endpoint or a new Strawberry integration package.

## Install

Python >=3.11 and Node >=20 are required. Recorded validation used Python 3.13.5, Node 22.22.3, Strawberry 0.341.3 and MCP 2.3.0 on macOS arm64. Node 20 and other operating systems were not directly tested for this example. The supplied wheel hashes are the exact macOS arm64 / Python 3.13 resolution; on other platforms resolve `requirements.in` into your own platform lock instead of claiming this lock is universal.

From this directory in a checkout of this repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
.venv/bin/python verify_strawberry.py --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The development-release tarball SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is a real GitHub source distribution, not an npm registry publication. Installation downloads dependencies; the subsequent planning test is offline. Validation reused an already installed byte-identical copy of all 13 tarball files, rather than claiming a fresh npm dependency installation in this example.

## Query shape and context lifetime

`planning_schema.py` exports `schema` and the `planning_context(node, cli, guard=None)` async context manager. Pass that context to `await schema.execute(document, variable_values=..., context_value=context)`. It opens one genuine initialized MCP session, verifies the four-tool contract, and closes the process before returning from the context. A per-context asyncio lock serializes sibling resolvers because GraphQL can schedule them concurrently.

```graphql
query {
  catalog(query: "tiktok", limit: 2) {
    ok
    tool
    providerDataRequestSent
    data
  }
}
```

```graphql
query Preview($parameters: JSON!) {
  operation(operationId: "tiktok_profile") { ok data }
  preview(operationId: "tiktok_profile", parameters: $parameters) {
    ok
    providerDataRequestSent
    data
  }
}
```

Synthetic variables, not a real account lookup:

```json
{"parameters":{"handle":"synthetic_example"}}
```

The preview contains the planned URL, bundled price-version estimate and `request_sent: false`. A planned `/v1/` URL is request metadata, not a documentation landing page or proof that a paid endpoint was called. Real website documentation is linked above.

## Validation boundaries

GraphQL rejects an unknown `executeRequest` field and a string supplied to an `Int` before invoking MCP. Resolver checks reject limit 26, a query longer than 200 characters, operation IDs outside 1–100 characters, and non-object / nonfinite / encoded-over-64KiB parameter payloads. The four representative GraphQL error cases were actually tested. This is not a GraphQL transport/body-size defense: no HTTP server or request parser is installed or tested here.

The `JSON` scalar deliberately does not know each API operation's parameter schema. `{ "unknown_parameter": "synthetic" }` reaches `preview_request` and returns `ok: false`, with no provider request. Call `operation` to inspect the bundled input schema first. Unknown operation IDs also return a local MCP error. No automatic retries, pagination or top-ups are implemented.

The genuine MCP server advertises four tools, including a disabled `execute_request`; this GraphQL schema exposes only catalog, operation and preview. Every subprocess receives an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false`, and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. No key field, execution mutation or paid request option is exposed.

## Recorded checks and limits

The verification script executed catalog=197, schema inspection, synthetic preview, nested-input rejection, unknown-operation rejection, four GraphQL rejection cases, and two aliased catalog siblings. Seven genuine tool calls shared one session; maximum simultaneous MCP calls was 1; that session closed. Python socket attempts were 0, and the optional Node socket guard recorded 0 outgoing attempts. No model, provider or paid API calls ran.

Only `schema.execute` was tested, not an ASGI server, browser IDE, production authentication layer, query-complexity limit, hosted MCP OAuth flow, or a public endpoint. Do not expose this example to untrusted network traffic without implementing those separate controls.

The catalog is the fixed 197-operation snapshot labelled `2026-11-23.2`; preview prices are historical estimates, not live quotes or a server billing cap. A matching live schema label does not establish parity with the bundled snapshot; current optional headers and response codes can differ. Free local installation and planning do not provide free data execution. Real API use requires the customer's own valid SocialMediaScraper credentials and prepaid credits, with current terms, schemas and prices checked in the [official docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/). The separate hosted MCP has six documented tools; this example does not exercise it.

This original example retains the repository MIT license. Strawberry, MCP and other dependencies retain their own licenses.
