# Microsoft.Extensions.AI: check MCP AIFunction results before adding IChatClient

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT console example invokes real MCP tools through **Microsoft.Extensions.AI.AIFunction**, builds a three-tool `ChatOptions` collection, and validates request planning without constructing an `IChatClient` or calling a model. It is useful when preparing tool definitions and checking success/error handling before enabling model-driven selection.

## Pinned installation

Actually tested: **Microsoft.Extensions.AI.Abstractions 10.11.0**, **ModelContextProtocol.Core 2.4.0**, **.NET SDK 10.0.103 / net10.0** and **Node 22.22.3**. The four-package NuGet lock is included. No model provider package, model weights, secret store or cloud resource is needed. Other versions, model loops and desktop host applications were not tested.

Download all six files in this directory into a fresh project folder, then install the public Node development archive:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
env DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_GENERATE_ASPNET_CERTIFICATE=false \
  dotnet restore PlanningFunctions.csproj --locked-mode --configfile NuGet.Config --packages .packages
env DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_GENERATE_ASPNET_CERTIFICATE=false \
  dotnet build PlanningFunctions.csproj --no-restore
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
dotnet bin/Debug/net10.0/PlanningFunctions.dll \
  "$NODE_EXECUTABLE" "$MCP_ENTRY" "$PWD/deny_network.mjs"
```

The archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is the existing GitHub development archive, **not npm registry publication**. Package metadata 0.1.1 and unchanged server runtime 0.1.0 are separate. The example source is newer than that immutable archive.

Fresh setup downloads dependencies. Our actual test reused the already installed, byte-verified Node archive and four NuGet packages from this task's private cache; it did not repeat a fresh empty-cache installation. The reused NuGet archives were freshly matched against their original SHA-256/SHA-512 records, and `restore --locked-mode` validated the lock. ZIP archive digests and NuGet's lock content hashes are distinct values. Global NuGet configuration and credentials were not used. No .NET runtime, SDK or provider dependency was downloaded for this experiment, and development-certificate generation was disabled.

## Actual AIFunction behavior

`McpClient.ListToolsAsync` returns four genuine `McpClientTool` objects. These implement the `AIFunction` abstraction. The example selects only `search_operations`, `inspect_operation` and `preview_request`, assigns those three to actual `ChatOptions.Tools`, and explicitly invokes them using `AIFunctionArguments`.

The result handling matters. The first attempt assumed every `InvokeAsync` result would be a JSON MCP envelope and failed. In this tested combination, successful calls returned **Microsoft.Extensions.AI.TextContent** carrying the server JSON, while an invalid input returned **System.Text.Json.JsonElement** containing the MCP `isError` envelope. The corrected helper handles those two observed forms explicitly, preserves the error flag and rejects unrelated shapes. It does not interpret returned content as instructions.

Verified checks:

- Four tools discovered; exactly three planning AIFunctions included in `ChatOptions`.
- Search reads the fixed **197-operation catalog** with `request_sent=false`.
- Inspection of `tiktok_profile` exposes the required `handle` schema.
- Preview uses explicitly **synthetic** `example_creator` input, with `request_sent=false`.
- An unexpected nested input field remains an error through the AIFunction layer. It is not treated as successful data.
- The execution function is not registered or invoked; no chat client, model or provider query is created.

The Node preload rejects outgoing sockets and reported zero attempts. The .NET `EventListener` observes managed `Socket.ConnectStart` and HTTP `RequestStart` events; both counts were zero. The managed event listener is observation, not a complete network sandbox or security audit. The client and local server exchange real stdio messages; no model or MCP client is mocked. A 60-second cancellation deadline bounds the example.

## Credentials, billing and scope

The child process does not inherit environment variables and receives an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`.

Free code installation/discovery/schema/preview does **not include free API data**. Actual provider requests need a customer's own account/key, prepaid balance and current per-operation charges. Keep credentials out of source, and read current official docs and pricing before enabling execution.

Tool filtering prepares a model-facing tool set; it is not proof of authorization enforcement for every direct-call path. Server-side paid execution remains disabled independently. This test does not validate `FunctionInvokingChatClient`, model-driven selection, approval UI, live provider availability, paid retries or the separately documented hosted six-tool OAuth endpoint.

The bundled catalog/price label `2026-11-23.2` is a historical snapshot, not a current quote, provider-enforced spending limit or availability promise. Current official schemas can retain operation labels while adding optional `x-price-version` headers or response codes.

Original example and guard: MIT under the repository license. Dependencies retain their own licenses. AI-assisted implementation, testing and documentation; no Microsoft affiliation, upstream approval, personal human-review attestation or production-user claim. This is an author-maintained source example, not an upstream .NET contribution or an independently published NuGet integration package.
