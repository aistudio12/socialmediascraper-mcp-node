# SocialMediaScraper MCP — native Node.js adapter

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing)

[SocialMediaScraper](https://socialmediascraper.org/) provides the data API used by this MIT native Node.js adapter. Source is public at [aistudio12/socialmediascraper-mcp-node](https://github.com/aistudio12/socialmediascraper-mcp-node). Version 0.1.1 changes packaging metadata and documentation only; the original 0.1.0 GitHub development release remains separate and unchanged.

The [GitHub v0.1.1 development prerelease](https://github.com/aistudio12/socialmediascraper-mcp-node/releases/tag/v0.1.1) is publicly downloadable. Use the explicit release URL below for installation. npm registry publication is separate and is not claimed; a package-name lookup or earlier 404 does not reserve a name. The latest source documentation and framework examples may be newer than the immutable development archive.

This MIT-licensed adapter exposes four MCP tools to a local MCP host using the official TypeScript MCP SDK v2.4.0. Runtime code is native JavaScript/Node.js: it does not launch Python, install a Python client, or proxy commands through a shell. The bundled, versioned catalog contains 197 SocialMediaScraper customer operations across public profiles, posts, comments, transcripts and other social research workflows. Account/internal endpoints are excluded.

The adapter code is free. **SocialMediaScraper data requests require your own customer API key and prepaid balance; per-operation charges apply.** Open source adapter code does not make the hosted service or its data free. Catalog statuses and prices are historical metadata, not proof of live service availability or a live quote.

## Preview-only OCI image (separate entrypoint)

The [GHCR package](https://github.com/aistudio12/socialmediascraper-mcp-node/pkgs/container/socialmediascraper-mcp-preview) publishes tag `v0.1.1-preview1` and the immutable runtime digest below. No `latest` tag is claimed. This image uses the hash-verified Node v0.1.1 development archive and the four-tool, 197-operation dated catalog, but its shipped entrypoint explicitly disables execution and ignores paid-execution environment settings. The ordinary Node client instructions below describe a different opt-in configuration. Overriding or modifying the image entrypoint is outside this preview configuration.

```sh
docker run --rm -i --network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862
```

A compatible container runtime and stdio MCP client are required; no account/API key is required for this configuration. Review the [container build, configuration, checks and limits](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/df83c8c6fdf4228aabbfcefd19ab9727c5f3b372/examples/container). Free MIT planning is separate from paid data retrieval. This is not Docker MCP Catalog approval or a hosted endpoint. Build/dependency downloads require network access; the documented invocation disables external container networking. No model, hosted OAuth or paid data call was tested.

Actual Ubuntu checks passed for `linux/amd64`: [build and publish](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46527172024/job/142231164555), then [a fresh anonymous digest pull and 11 real SDK stdio checks](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46527539193/job/142232483075) with an empty Docker credentials directory. Runtime containers used disabled external networking and no provider key. Other architectures, desktop MCP clients and hosted/data execution were not tested. The old `9d08...` metadata is an in-toto provenance attachment, not a runnable image; use only the runtime digest above.

## Requirements and local installation

This package and the installed official SDK v2.4.0 declare Node.js **>=20**. The original checks used Node 22.22.3. On 2026-12-06, the same hash-verified v0.1.1 archive and retained dependencies also passed real SDK stdio discovery and four offline/default-disabled tool calls with **Node 20.19.6 on macOS arm64**, using that executable for both client and server. This reused an existing installation; it was not a clean dependency installation. A separate [Ubuntu Linux x64 consumer CI run](https://github.com/shisan12323/socialmediascraper-node20-docs-contribution/actions/runs/47641219981) also passed with Node 20.19.6 after installing the verified archive and client SDK 2.4.0 into a fresh isolated prefix. See the [reproducible Node 20 check and dated evidence](examples/node20-runtime-verification/README.md). Other Node 20 patch versions and desktop MCP host apps were not tested. No global installs are required.

From the source directory:

```sh
npm ci --ignore-scripts
npm test
npm pack --ignore-scripts
```

Install the verified GitHub development archive in a new local host project:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
```

Archive SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This identifies the existing downloadable v0.1.1 asset, not a newly packed checkout. Package metadata says 0.1.1; the unchanged MCP runtime still reports 0.1.0. Installation downloads package dependencies, while the offline tool workflow below sends no provider request. The CLI waits for an MCP client on stdin/stdout; launching it alone does not fetch data.

For an already downloaded copy, `npm install --ignore-scripts /absolute/path/socialmediascraper-mcp-0.1.1.tgz` is also supported.

Configure an MCP host to launch the local installed CLI with a Node >=20 executable:

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "/absolute/path/to/node",
      "args": ["/absolute/path/to/project/node_modules/socialmediascraper-mcp/src/cli.js"],
      "env": {
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0"
      }
    }
  }
}
```

Replace paths with actual local paths. Default configuration is offline; no key is needed for discovery, inspection or preview. The CLI's stdout contains MCP protocol messages only. There are no install hooks, telemetry, automatic catalog refreshes or outgoing API calls on startup.

## Verified framework client examples

- [FastMCP client-only example](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/3cf13cf3b3241a4c14ba46e35b100dab764f21f4/examples/fastmcp): `fastmcp-slim[client]==4.2.6` and `mcp==2.3.0`; actual stdio discovery, inspection, synthetic preview, invalid-input rejection and default-disabled execution refusal. Python and Node network guards each recorded zero attempts. No LLM is configured.
- [Haystack MCPToolset and ToolInvoker example](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/8f57d88cec09952565e8a9a67ecf370701f34f0f/examples/haystack): actual Haystack 2.23.0 / mcp-haystack 2.2.0 Pipeline with only the three offline tools. This pinned example does not claim support for Haystack 3.5, whose ToolInvoker import failed during the initial compatibility attempt.

Both examples include executable setup instructions and use the same public development archive above. They were run on Python 3.13.5/macOS arm64 and Node 22.22.3, with zero model/provider/paid calls. They do not establish desktop-host, hosted OAuth or live-data compatibility, and they are independent examples rather than framework certification. Current [API documentation](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing) govern any separately approved real data call.

## Four tools

| Tool | Behavior |
| --- | --- |
| `search_operations` | Offline query/platform search with bounded local pagination; returns snapshot prices and statuses. |
| `inspect_operation` | Offline JSON schema, alternative required fields, price version and pagination field documentation. |
| `preview_request` | Offline parameter validation, URL/body and exact snapshot USD estimate. Accepts a decimal-string optional estimate ceiling and request count, but sends no request and enforces no billing cap. |
| `execute_request` | Optional single paid API request, requiring all operator and per-call gates below. |

Example offline preview arguments:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example"},
  "idempotency_key": "research-profile-001",
  "request_count": 1,
  "max_total_usd": "0.01"
}
```

Use `inspect_operation` to obtain the actual schema. Query fields are not coerced; POST requests use a validated JSON body. Unknown fields, unsafe credentials/headers, nonfinite numbers and credential-bearing URLs are rejected. Parameters have a 64 KiB serialized limit and 20-level nesting limit. `request_count` in preview is an estimate multiplier, never an execution loop.

Source metadata has `channelId` in six YouTube alternative-field groups, while their actual query schemas use `channel_id`. The adapter resolves camelCase metadata to the existing snake_case schema field only when that field exists, and inspection exposes both normalized and original groups. It does not mutate the pinned source catalog or invent a new API parameter.

## Explicitly enabling real paid execution

Keep execution disabled until the operator has verified current pricing and the end user has approved the operation, parameters and cost. Configure secrets through your MCP host's secure environment mechanism; never put a key in tool arguments, command-line arguments, source, prompts or logs.

Required process environment settings:

- `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=true` — exact lowercase string; defaults disabled.
- `SOCIALMEDIASCRAPER_API_KEY` — the customer's secret API key, obtained directly from SocialMediaScraper.
- `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD` — a positive decimal USD estimate ceiling, e.g. `0.01`; defaults `0`.

Each execution additionally needs `confirm_paid_request: true`, `confirmed_unit_usd` as a decimal string equal to the preview's snapshot unit price, `confirmed_price_version` equal to that preview's price version, validated `parameters` and a fresh `idempotency_key`. Confirmation defaults false. A model setting the boolean is not independent proof of human consent; host operators must enforce approval for paid tools. The tool's annotations flag its side effects, but annotations are not access controls.

Example execution structure, after separately obtaining approval for a current preview:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example"},
  "idempotency_key": "approved-profile-001",
  "confirmed_unit_usd": "0.002444000",
  "confirmed_price_version": "2026-11-23.retail-1",
  "confirm_paid_request": true
}
```

These price values are from the bundled snapshot and are illustrative, not a current offer. The request sends only the documented key and idempotency headers; it does not invent a server-enforced price-lock header. There is no OAuth callback implementation: this local adapter authenticates API requests with a customer key.

## Transport, reservation and billing limits

Execution sends exactly one native HTTPS request to **https://socialmediascraper.org/v1/**. The caller cannot select a base URL, alternate host, headers or method. No redirects are followed, including redirects to another path on the same site. TLS certificate validation uses Node defaults. No automatic retries, pagination, credential refresh, balance top-up or fallback service exists. Responses are bounded to 2 MiB; compressed responses are rejected. The entire transport has a 45-second deadline including connection and response reading. Response JSON is untrusted data, never executable instructions.

USD arithmetic uses 9-decimal integer units. Before any network await, a synchronous ledger atomically reserves the snapshot unit price for the API key and records the idempotency key. Concurrent calls cannot race past that local reservation. A repeated key is blocked in the same adapter instance. Reservations remain consumed after HTTP errors, redirects, timeout, malformed/oversized data and unknown outcomes. Check upstream request status before authorizing another attempt; a failure can still be charged. At 100,000 remembered attempts per key, the adapter stops accepting further attempts in that instance.

**This is a conservative process/adapter-instance snapshot estimate, not a hard server billing cap.** The standalone CLI uses one adapter instance. Restarting it, creating another factory instance, running multiple workers or using other clients creates independent ledgers. Price changes, upstream billing semantics and other spending are outside this ledger. Customer-approved live pricing, server-side balance controls and spending monitoring remain necessary. No live balance or request-status lookup is performed automatically. Idempotency is sent upstream, but this package does not claim to have tested upstream idempotency or exact billing behavior.

## Verification and publication status

24 Node tests cover the 197 schema/price snapshots, parameter validation, exact arithmetic, concurrent reservations, duplicate attempts, opt-in/confirmation failures, bounded mocked HTTPS, redirect refusal, deadline, response truncation and redaction. A genuine SDK v2 client launches the genuine SDK v2 server over stdio, lists all four tools, calls offline tools, verifies disabled execution and performs an enabled execution through a **test-only HTTPS mock**. The mock is excluded from the npm tarball. No real paid API query or desktop-host end-to-end test has been performed.

See [PROVENANCE.json](PROVENANCE.json), [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) and [PUBLICATION_STATUS.md](PUBLICATION_STATUS.md). Source repository: https://github.com/aistudio12/socialmediascraper-mcp-node . Repository availability alone does not establish npm registry availability. After a version is actually listed, a registry install is `npm install --ignore-scripts socialmediascraper-mcp@0.1.1`; until then use the verified local tarball or source instructions above. The existing Python implementation is a source reference, not the runtime dependency: https://github.com/aistudio12/socialmediascraper-mcp .

Official SDK dependencies have their own licenses (SDK v2 Apache-2.0); this project's source and copied SocialMediaScraper catalog are MIT. npm resolves dependency licenses with their respective packages.

## Source snapshot and package identity

The unchanged catalog is a fixed 197-operation snapshot labeled `2026-11-23.2` (SHA-256 `e58d0cbcded712fe170c92605f6f15e8758f7ba9efbd29e4ce11a0aaeaae0810`). A later official schema can retain the same label and operation count while changing fields, optional `x-price-version` headers or response codes. This adapter does not automatically consume those additions or send a price-lock header. Recheck [current API documentation](https://socialmediascraper.org/docs/), [operations](https://socialmediascraper.org/apis/), [OpenAPI](https://socialmediascraper.org/openapi.json) and [pricing](https://socialmediascraper.org/pricing) before paid execution. Free installation and offline preview do not include free API data.

The package version is 0.1.1; unchanged MCP runtime metadata still reports server version 0.1.0. That known difference is retained to avoid changing previously verified runtime code in this packaging revision. `PROVENANCE.json` records the original dated preparation observation; its then-unpublished repository/package fields are historical, not the current distribution status.


## Choose a verified client example

**Installation platform:** the fully hashed Python wheel locks record CPython 3.13.5/macOS arm64; they are not universal Linux/Windows locks. See [environment and lock-file scope](CLIENT_INSTALLATION.md) before copying an installation command on another platform. These client checks do not establish other-platform support; the separate FastAPI example below has its own subsequent Linux verification.

These client/tool-invocation examples live in GitHub source and were added after the immutable v0.1.1 development archive. Download the linked example files separately; install the unchanged `98d24faf...` archive using the explicit URL above. The examples are not additional files inside that archive and do not imply npm registry publication.

| Client | Versions actually checked | What the example checks | Immutable source |
| --- | --- | --- | --- |
| FastMCP Client | 4.2.6; MCP 2.3.0 | 4 tools, preview and disabled execution | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/3cf13cf3b3241a4c14ba46e35b100dab764f21f4/examples/fastmcp) |
| mcp-use MCPClient | 1.7.1; MCP 1.30.0 | Direct sessions without MCPAgent; telemetry disabled | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/b33af969e4955c6409ec4f41b174ae74786b29f9/examples/mcp-use) |
| Strands MCPClient | 1.68.0; MCP 1.30.0 | 4 discovered /3 filtered; filtering is not execution permission | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/657b3ead965fadf086e00ce59fcf1ba1aeb82c49/examples/strands) |
| Semantic Kernel (.NET) | Core 1.82.0; MCP.Core 2.4.0 | Real Kernel.InvokeAsync; success TextContent and isError envelopes | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/347e8df4ab6922f7da8adfdf05a72f2b08a4c378/examples/semantic-kernel) |
| Official C# MCP SDK | Core 2.4.0; .NET 10.0.103 | Standalone stdio client, no model; default execution refusal | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/4ef4cbfdd3078682d791258d7b95a92e743aae16/examples/csharp) |
| Haystack | 2.23.0; mcp-haystack 2.2.0 | Real MCPToolset/ToolInvoker; 2.23 pairing passed, initial 3.5.0 pairing failed | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/8f57d88cec09952565e8a9a67ecf370701f34f0f/examples/haystack) |
| Microsoft Agent Framework | Core 1.26.0; MCP 2.3.0; tenacity 9.2.1 | Real MCPStdioTool component without an Agent; ToolExecutionException checked | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/d1e649f205084fcc6c42c13bd7ebdaeb47ad6e04/examples/agent-framework) |
| mcp-agent | 0.2.6; MCP 1.30.0 | Real MCPApp/Agent without an LLM; 3 namespaced allowed planning tools | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/38637696db10b64e26843057472fc61b3458705e/examples/mcp-agent) |
| Microsoft.Extensions.AI | Abstractions 10.11.0; MCP.Core 2.4.0 | Actual AIFunction + ChatOptions; success TextContent and error JsonElement, no IChatClient | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/19f831f25391a73453e441ab2bea898589d6bc2d/examples/extensions-ai) |
| Google ADK | 2.15.1; MCP 2.3.0 | Real McpToolset and in-memory contexts with agent=None; 4 discovered /3 planning tools, no Agent or Runner | [Install and run](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/6c6699fe111b7ec09a99f68202e79bac6a6d781d/examples/google-adk) |

Use separate client environments and each example's lock file: some Python examples use MCP 1.x, while FastMCP, Agent Framework and Google ADK use MCP 2.x. Every linked guide documents prerequisites, synthetic inputs, observed output/error handling and its exact validation limits. Semantic Kernel's current upstream recommends Microsoft Agent Framework 1.0 as its successor; the SK example does not test Agent Framework.

These runs configured no model and made no provider-data or paid requests. Free local installation/discovery/schema/preview is not free data execution: actual API data needs your own account/key and prepaid balance. The archive still contains the fixed 197-operation `2026-11-23.2` snapshot; consult current official docs/pricing before execution. Hosted OAuth, model/agent selection, desktop approval UI and live provider delivery are outside these example checks.

## Local HTTP planning example

The separately verified [FastAPI planning API](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/f5f8161f98615bd678d94ba01620de2f9996b52e/examples/fastapi-planner) adds three local HTTP planning paths, real MCP lifespan ownership, native body limits and ASGI/Uvicorn checks. It exposes no paid execution route, made no provider calls, and was not deployed to the official website or a cloud service. Its unchanged verification suite also passed in one standard Ubuntu24.04 x86_64/Python3.13.5/Node22.22.3 run; the linked guide records that Linux dependency resolution separately from the macOS hash lock. This source example is separate from the ten client examples and the immutable development archive.

## Local A2A request-planning service

The original [A2A JSON-RPC 1.0 service and standard-client verifier](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/f16e0a9b9370508a70b32fc53092fa9231064e30/examples/a2a-planner) compose three planning skills with genuine local MCP stdio calls. Recorded versions are a2a-sdk 1.4.0, MCP 2.3.0 and Uvicorn 0.55.0 on CPython 3.13.5/macOS arm64 and Node 22.22.3. The guide includes isolated installation, synthetic messages, a real Agent Card and explicit business-error handling: HTTP 200 does not itself mean a valid plan. Nine real HTTP responses and four closed MCP sessions were checked with zero external Python/Node socket attempts, model calls or provider/paid requests; the one intentional Python loopback connection is separate. Standalone CLI startup/card retrieval and normal Ctrl-C shutdown were also checked.

This is a local deterministic planning example, separate from the ten client examples and the development archive. It supplies no hosted A2A endpoint, model reasoning or live data execution. Streaming, durable Tasks, cancellation, push notifications, production authentication and other-platform A2A installs were not tested. Actual SocialMediaScraper data still requires the customer's own key and prepaid credits at current [pricing](https://socialmediascraper.org/pricing/); the [official API docs](https://socialmediascraper.org/docs/) govern live use.

## Local developer interfaces

These original source examples make the same fixed local adapter usable through framework HTTP/GraphQL interfaces, browser forms and reactive UI, an explicit state machine, a terminal UI or typed CLI commands. They are separate from the ten client examples and the immutable development archive; download the linked source files and use the recorded platform-specific locks. Every guide starts with the official website/docs/pricing and explains that free local planning is not free API data.

| Interface | Versions and actual scope | Immutable install guide |
| --- | --- | --- |
| Litestar HTTP planning | Litestar 2.25.0 / MCP 2.3.0 / Pydantic 2.14.4 / Uvicorn 0.55.0. Native DI/lifespan, actual ASGI and loopback HTTP, three concurrent calls serialized, body/type/input errors, two closed stdio contexts. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/58e28f53a89e8a236a494805ee8b22fe953e5806/examples/litestar-planner) |
| Textual terminal UI | Textual 8.2.8 / MCP 2.3.0. Actual headless run_test/Pilot keyboard and button events, read-only output and five closed stdio sessions. Interactive terminal/emulator behavior was not independently tested. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/a2df167fa8ca2e2e3eaf8c1feac18d2450f4f56a/examples/textual-planner) |
| Typer planning CLI | Typer 0.29.3 / MCP 2.3.0. Native CliRunner checked catalog/schema/preview and exit errors; a standard Python CLI subprocess separately checked catalog. Five stdio sessions closed; no shell-completion installation. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/0d3140f53cc722fbd5892deb08b1b816cdd2cb42/examples/typer-planner) |
| Strawberry GraphQL queries | Strawberry 0.341.3 / MCP 2.3.0. Real async schema.execute, explicit Info.context, one closed session, seven tool calls with sibling calls serialized; GraphQL and operation-specific input errors. No HTTP server tested. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/6e11f76c8a8c997c667f1e02bd6fb899e7e74187/examples/strawberry-planner) |
| FastHTML browser forms | python-fasthtml 0.15.1 / MCP 2.3.0. Native FT forms and ASGI tests (six closed sessions), plus real browser catalog/inspect/preview buttons over a loopback Uvicorn listener (three closed sessions). No CDN/HTMX assets or public deployment. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/9ece4dedb35e5e7e9c093f392f2cd72862b1c78b/examples/fasthtml-planner) |
| Hono Node request handling | Hono 4.13.23 / MCP client 2.4.0. Real app.request, native query/JSON validators and bodyLimit; six closed stdio sessions, eight request rejections without another process. Node-only; HTTP listener and Workers not tested. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/f35915b526a09bd87021d5dbbc37305d2764da03/examples/hono-planner) |
| XState v5 planning workflow | XState 5.33.4 / MCP client 2.4.0. Three real machine actors, guarded search/inspect/preview order, eight closed sessions, explicit failed/restart flow and no EXECUTE transition. No persistence or mid-call cancellation claim. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/c9d7bdaa0ffd882519dd5bcdebf887aa70a896dc/examples/xstate-planner) |
| Vue 3 local workbench | Vue 3.5.46 / MCP client 2.4.0. Real browser Composition API interactions and local assets/backend, catalog/schema/synthetic preview, stale result cleared for bad JSON, five closed sessions. Public CLI startup and connection shutdown tested; no production-site deployment. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/06bd5585ee488f7b449b301af76ba8c70281a845/examples/vue-planner) |
| Shiny Core reactive browser UI | Shiny 1.9.0 / MCP 2.3.0. Actual WebSocket browser events through reactive.effect/event, render.text, catalog/schema/preview and input errors; six closed stdio sessions. Local Python/Node app, not Shinylive or public hosting. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/f6fbfa7e04701120aa9cdf84f257bb955c1744df/examples/shiny-planner) |
| Svelte 5 server-rendered forms | Svelte 5.59.2 / MCP client 2.4.0. Real server compiler/render and browser HTML forms, six closed stdio sessions and seven loopback HTTP rejections. No client hydration, SvelteKit or hosted deployment tested. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/feb460dd37932318caa4c6b22046fb7c4bd6f689/examples/svelte-planner) |
| Zod strict planning envelope | Zod 4.6.7 / MCP client 2.4.0. Ten invalid envelopes rejected before process startup, six closed library stdio sessions, plus an independently executed stdin CLI preview. Operation-specific validation remains in the MCP; no TypeScript inference test. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/7c0022fc98ef3a23d105e0048847cf19cd7ccc16/examples/zod-planner) |
| H3 v2 request validation | H3 2.0.8 / Zod 4.6.7 / MCP client 2.4.0. Actual app.request/app.fetch and native Standard Schema query/body validation, six closed sessions and unknown-length body-size rejection. In-process Request/Response checks; no HTTP listener/Nitro/Workers test. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/cb94eb003bd44df789f33fd48b91ff1afeb2c11e/examples/h3-planner) |
| aiohttp persistent planning connection | aiohttp 3.14.5 / MCP 2.3.0. Real cleanup_ctx/AppKey, one task-owned stdio context across nine calls and 20 actual loopback HTTP requests; three concurrent previews serialized. Separate standalone startup/browser homepage/normal shutdown checked with zero tool calls. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/27a283b73b1aa5dcec1770a59be40386e8067c98/examples/aiohttp-planner) |
| htmx HTML-fragment workbench | htmx 2.0.11 / MCP client 2.4.0. Actual local browser form submissions and explicit400/422 error swaps with stale-result clearing;18 real HTTP checks and a separate seven-submission browser run, six closed sessions in each. No CDN or public hosting. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/65c70a2869dca5464d9604dd0d8d6b421733be33/examples/htmx-planner) |
| RxJS cold serial planning | RxJS 7.8.2 / MCP client 2.4.0. Real defer/from/concatMap, six invalid batches before process startup, cleanup before emission and genuine errors stopping queued steps; six closed suite sessions plus a separate three-session public CLI. No Promise-abort or durable-workflow claim. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/0aa12f470f4d0a26ac25131f697dc0bd11aae923/examples/rxjs-planner) |
| Koa request context across stdio | Koa 3.3.0 / bodyparser 6.1.0 / MCP client 2.4.0. 21 real loopback HTTP requests, eight closed sessions, three concurrent previews with matching currentContext before/after await; 12 invalid requests start no extra child. No disconnect/load/auth-hardening claim. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/2af3c963b013bab5fd0e6f25d6ecd6e73008b7f5/examples/koa-planner) |
| Rich terminal lifecycle CLI | Rich 15.0.0 / Python MCP 2.3.0. Actual pipe, OS pseudo-terminal stderr and JSON-only CLI checks; four closed sessions/11 calls and five invalid JSON cases before spawn. Human output stays on stderr, JSON on stdout. Existing task dependencies reused. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/3378b33f512f450f7857710fcb4b1b2e6b75931b/examples/rich-planner) |
| APScheduler finite planning jobs | APScheduler 3.11.3 / Python MCP 2.3.0. Two actual one-shot in-memory date jobs, executed/error/shutdown events, two closed sessions/four calls, zero remaining jobs. Not 4.x, persistent, recurring, shared-store or crash testing. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/29af8880c541248ee4ee80e8dc545c7060ee3d71/examples/apscheduler-planner) |
| HTTPX plan serialization | HTTPX 0.29.0 / Python MCP 1.30.0. One real closed stdio session/four planning calls produces GET/POST plans; actual HTTPX request encoding with two entirely synthetic MockTransport responses and nine rejected envelopes. No live API/auth/TLS/redirect test; dependencies reused. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/e35c7e1073eb92cece15cb16e75d81d33ac6d5d0/examples/httpx-plan-serialization) |
| tqdm finite preview batch | tqdm 4.70.1 / Python MCP 1.30.0. JSONL stdout and stderr progress; continue mode attempts all three inputs, while early-stop records one unattempted input and closes its session/bar. Three actual suite/CLI sessions and 13 planning calls; no data retrieval. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/3c063d8263f8ce6fd4f3c11d9ba713da55388c96/examples/tqdm-batch-planner) |
| AnyIO idle-session cancellation | AnyIO 4.16.0 / Python MCP 1.30.0, asyncio/macOS. Two completed previews signal Events before task-group cancellation; both SDK contexts unwind and both owned Node subprocesses are reaped. Not in-flight request cancellation or Trio testing. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/56abd2d5345e9c4700e7d8c1ee1b98877275978e/examples/anyio-session-lifecycle) |
| D3 catalog preprocessing | d3-array 3.2.5 / d3-dsv 3.0.2 / MCP client 2.4.0. Real SDK metadata for 197 operations, grouping/filtering, 15 inspected parameter rows, CSV round-trips and strict JSON. Two closed sessions/ten planning calls; not a DataFrame, rendered chart or current-price check. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/65e5cbce4ed128c585c6627ae2705d7595fcf0d8/examples/d3-catalog-qa) |
| jsonschema request preflight | jsonschema 4.26.0 / Python MCP 1.30.0. Real inspected schemas and JSON Pointer diagnostics; four invalid core cases skip preview, while an empty object passes core schema but fails the adapter alternative-required check. Two closed sessions/ten planning calls; not full OpenAPI validation or execution approval. | [Install and verify](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/27f82c330b7cb70c847d63c87188171105326e3f/examples/jsonschema-preview-preflight) |

Recorded environment: macOS arm64 and Node 22.22.3; Python-based examples additionally used CPython 3.13.5, while the Hono/XState/Vue/Svelte/Zod/H3/htmx/RxJS/Koa examples do not require Python. These interface checks made zero model/provider/paid calls; socket guards observed zero external attempts (the Litestar HTTP run had one intentional Python loopback connection, the aiohttp HTTP suite had three and the Koa suite four; FastHTML/Vue/Svelte/htmx browser requests used local HTTP, and Shiny additionally used a local WebSocket; their app processes made no outbound connections). They do not establish other-platform, hosted OAuth, live data delivery or production authentication support. Execution remains independently disabled with budget 0 and an empty key in every example. The 197-operation catalog is historical; consult current official API docs and pricing before separately authorizing real data access.
