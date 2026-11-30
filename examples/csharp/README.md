# C# client: inspect and preview before enabling a data request

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This MIT example uses the **official ModelContextProtocol.Core 2.4.0** client to connect to SocialMediaScraper's existing native Node.js MCP adapter over local stdio. It does not create a C# MCP server or require an LLM. Use it when a .NET application needs to inspect a social-data operation's input schema and build a request preview before a person configures paid execution.

## Prerequisites and installation

Verified with .NET SDK **10.0.103** (`net10.0`), Node.js **22.22.3**, and the existing GitHub development archive below. Other frameworks, desktop clients, hosted OAuth and live data execution were not tested. The package declares Node >=20; Node20 was not directly tested.

Download these six files into a task-specific directory. Install the public development archive into that directory:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz

dotnet restore OfflineClient.csproj --configfile NuGet.Config --locked-mode
```

The archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is a **GitHub development prerelease**, not a claim of npm registry publication. Its package metadata is 0.1.1; the unchanged runtime still reports 0.1.0. NuGet restores four pinned dependencies; no chat-completion provider implementation is needed. The SDK's AI *abstractions* dependency does not make a model call.

Setup downloads contact GitHub/npm/NuGet. Those installation requests are separate from the offline MCP verification. In our test the already-installed, byte-verified archive was reused; a fresh empty-dependency npm installation was not repeated for this example.

## Run the real client

From this directory, resolve your actual Node executable and installed entry point:

```sh
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
dotnet run --project OfflineClient.csproj --no-restore -- \
  "$NODE_EXECUTABLE" "$MCP_ENTRY" "$PWD/deny_network.mjs"
```

The client requires these three paths explicitly, uses a 60-second cancellation deadline and disposes the real MCP connection. It starts the child with **environment inheritance disabled**, no API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. The optional verification preload included here rejects outgoing sockets in the Node process and prints its blocked-attempt count to stderr.

The sequence is:

1. Discover the four server tools: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`.
2. Read the **197-operation fixed catalog** and inspect `tiktok_profile`'s `handle` input schema.
3. Preview the **synthetic** handle `example_creator`, with an explicit idempotency label; assert `request_sent=false`.
4. Add an unknown parameter and assert the actual MCP tool result is an error.
5. Call the execution tool with confirmation fields while process execution remains disabled; assert the tool refuses it. Confirmation does not override false/zero process configuration.

The cost value in the preview is a **string**; the example preserves that representation when supplying the confirmation field. Treating it as a JSON number caused our first run to fail before this correction. Tool output is parsed as JSON data and never executed as instructions.

Expected successful summary includes `catalog_operations: 197`, `inspection_passed: true`, `preview_request_sent: false`, `invalid_input_rejected: true`, and `execution_disabled: true`. The included Node verification guard reported `offline_network_guard_blocked=0` in the recorded run. No LLM, provider data or paid request was made.

## API authentication, costs and limits

Free source installation and local discovery/schema/preview are **not free data execution**. Actual provider data requests require your own SocialMediaScraper account, API key and sufficient prepaid balance. Consult the official API documentation and current per-operation pricing before enabling execution. Keep credentials outside the repository; this example intentionally accepts none.

The archive embeds the `2026-11-23.2` catalog and price snapshot. It is not a current quotation or a server-enforced account spending limit. The latest website schema can retain the same operation labels while adding optional headers such as `x-price-version` or response codes; do not assume identical bytes or universal compatibility.

The local adapter exposes four tools. The separately documented hosted MCP endpoint has six tools/OAuth and was not exercised by this C# example. A successful preview proves request construction, not live provider availability, an authenticated query, Gemini/Claude/Cursor host compatibility or a paid-operation result.

Failures remain visible: an unknown field produces a tool error; disabled execution remains refused. Missing prerequisites, process launch errors, non-JSON output and deadline expiry cause the console program to exit unsuccessfully. There is no retry loop that could silently repeat a paid request.

Original example and verification guard: MIT under the repository's existing LICENSE. The official C# SDK is a separately licensed Apache-2.0 dependency. This is an author-maintained client example, not an official SDK integration certification. Prepared with AI assistance and verified against the real local stdio process.
