# Semantic Kernel: decode MCP success and error results explicitly

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example converts real SocialMediaScraper MCP tools into **Semantic Kernel functions** and invokes them through `Kernel.InvokeAsync`, without configuring a model. It is intended for existing SK applications that need to inspect and preview a social-data request before introducing model-driven selection or paid execution.

Microsoft's current Semantic Kernel README recommends **Microsoft Agent Framework 1.0** as its successor. This example verifies the pinned SK client below; it does not establish Agent Framework, Agent, model or desktop-host compatibility.

## Versions and installation

Actually verified with **Microsoft.SemanticKernel.Core 1.82.0**, **ModelContextProtocol.Core 2.4.0**, **.NET SDK 10.0.103 / net10.0**, and the existing Node adapter on **Node 22.22.3**. Other versions were not tested. The adapter declares Node >=20; Node 20 was not directly tested.

Download all six files into a new directory:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
dotnet restore OfflineKernel.csproj --configfile NuGet.Config --locked-mode
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
dotnet run --project OfflineKernel.csproj --no-restore -- \
  "$NODE_EXECUTABLE" "$MCP_ENTRY" "$PWD/deny_network.mjs"
```

The GitHub development archive's SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is **not npm registry publication**. Package metadata 0.1.1 and the unchanged server runtime 0.1.0 are distinct. Our SK check reused the previously byte-verified installed archive; it did not repeat a fresh empty-dependency npm installation.

Setup uses GitHub/npm/NuGet network downloads. The fixed NuGet lock resolved 13 packages (~9.18MB archives). No model weights, model provider, new language runtime or paid account is needed for this client-only example. The recorded run used a private NuGet configuration/cache; no global NuGet configuration or token was used.

## Actual Kernel integration

The program starts the real Node CLI using a real `StdioClientTransport`. Environment inheritance is disabled, no API key is supplied, and execution remains explicitly false/zero. It discovers all four advertised MCP tools, then converts and registers only these three under plugin `SocialMediaScraper`:

- `search_operations`
- `inspect_operation`
- `preview_request`

`execute_request` is not registered as a Kernel function. That registration choice is a local routing boundary, not a server authorization claim. The child also remains `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` / `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`, with the independent Node socket-denial preload active.

The three functions are invoked through the actual Kernel, not directly substituted with SDK calls:

1. Read the **197-operation fixed catalog**.
2. Inspect `tiktok_profile` and assert the input schema includes `handle`.
3. Preview **synthetic** handle `example_creator`, with an explicit idempotency label; assert `request_sent=false`.
4. Add `unexpected_field` and assert the actual MCP schema error is preserved through the Kernel conversion.

No chat/model service is configured. The program uses a 60-second deadline, disposes the MCP connection, parses output as data and never executes instructions from tool responses.

## The return-shape detail found during the real run

Assuming every successful Kernel call returns a JSON object caused our first run to fail. With these pinned versions, a successful call produced `Microsoft.Extensions.AI.TextContent`; the JSON payload is in its `Text` property.

The invalid input returned a different shape: an MCP result envelope with `isError=true` and JSON text inside `content`. The Kernel invocation itself completed, so the absence of a thrown exception was not evidence of tool success. The example explicitly checks the error flag, reads the one text block, and asserts the underlying schema-error payload. Unsupported shapes fail visibly. Original failed-run logs were retained in the private validation evidence; the published corrected source passed the real run.

The successful summary included:

```json
{
  "advertised_tools": 4,
  "catalog_operations": 197,
  "kernel_schema_passed": true,
  "kernel_preview_request_sent": false,
  "invalid_input_rejected": true,
  "mcp_is_error_envelope_observed": true,
  "execution_function_registered": false,
  "model_calls": 0,
  "provider_calls": 0,
  "paid_calls": 0
}
```

The .NET application's managed `System.Net.Sockets` ConnectStart and `System.Net.Http` RequestStart event counters were 0; the Node outgoing-socket guard also reported 0 attempts. Those observations cover this application run, separately from installation downloads; they are not a general security audit or a desktop-host certification.

## Authentication, pricing and limits

Free installation and local discovery/schema/preview are **not free data execution**. Actual SocialMediaScraper provider requests need your own account, API key and sufficient prepaid balance. Review current official API docs/per-operation pricing before enabling execution; keep credentials outside source code. This example intentionally takes none and presents no live profile output.

The archive contains snapshot `2026-11-23.2`, not a live quotation or a server-enforced account spending cap. Current website schemas can retain an operation label while adding optional `x-price-version` headers or response codes. Matching labels do not establish identical current contracts.

The local adapter has four tools. The separately documented hosted six-tool/OAuth endpoint was not exercised. Agent Framework, model-driven tool selection, hosted authentication, desktop approval UI and live provider availability remain untested. The example does not register or invoke the execution function and makes no claim about paid-operation retry behavior.

Example source and verification preload: MIT under the repository's existing LICENSE. Dependencies retain their separate licenses. This is author-maintained software prepared with AI assistance and verified against a real local stdio process, not an official Microsoft/SK integration approval.
