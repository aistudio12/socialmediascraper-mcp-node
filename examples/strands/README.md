# Strands MCPClient: tool selection is not execution permission

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example uses Strands' real **MCPClient directly**, without creating an Agent, model, Bedrock client or live data request. A practical use is preparing a creator-research request for review: inspect the input contract, build a synthetic preview, and check the execution boundary before adding model-driven selection.

The distinction demonstrated here is specific: filtering a tool out of a candidate list does not grant or revoke permission to call it directly. The adapter's explicit false/zero process configuration is what refuses execution in this example.

## Versions and installation

Verified with **strands-agents 1.68.0**, **MCP 1.30.0**, **Python 3.13.5**, **Node 22.22.3** and the existing GitHub development archive below. The complete 47-wheel lock and SHA-256 hashes are included. Other versions, an Agent loop, desktop clients and hosted OAuth were not tested. The adapter declares Node >=20; Node 20 was not directly tested.

Download all five files into a new directory:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
```

The GitHub archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is a **development prerelease, not npm registry publication**. Package metadata 0.1.1 and the unchanged server runtime 0.1.0 are separate versions. This SDK check reused the already-installed, byte-verified archive; it did not repeat a fresh empty-dependency npm installation.

Setup uses GitHub/npm/PyPI downloads. The Python dependencies total ~28.6MB of official wheels; archives plus our private environment were ~96.5MB. Strands brings boto3/botocore as required dependencies. No optional provider extras, model weights, new language runtime, AWS credentials or cloud resources are needed for this client-only check.

## Run the real local stdio client

```sh
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_no_network.py \
  --node "$NODE_EXECUTABLE" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The verification wrapper rejects outgoing Python sockets before importing the actual framework. It removes AWS variables only from its own process and points the SDK at temporary empty AWS configuration/credential files; it does not read or modify your global AWS profile. The Node preload independently rejects outgoing sockets in the actual server process. These guards do not emulate MCP or replace tool responses.

The example disables OpenTelemetry SDK/exporters and EC2 metadata access. Its local `StdioServerParameters` supplies no API key and forces:

```text
SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false
SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0
```

Strands' context manager owns the real connection and background-thread lifecycle. Startup and each direct tool call have explicit timeouts; the recorded test launcher also bounded the complete process. There is no Agent or model invocation.

## Input/output and the filtering boundary

1. `list_tools_sync()` discovers all four advertised tools: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`.
2. `list_tools_sync(tool_filters={'allowed': [...]})` returns only the three planning candidates: search, inspect and preview. This is a candidate selection check; no Agent consumes them in this example.
3. `call_tool_sync` reads the **197-operation fixed catalog** and inspects `tiktok_profile`'s `handle` input schema.
4. A **synthetic** handle `example_creator` and explicit idempotency label produce a preview with `request_sent=false`.
5. An unknown parameter produces an actual Strands result with `status='error'`.
6. A direct, confirmation-bearing `execute_request` remains callable at the client-method level despite exclusion from that filtered list, but is refused by the adapter's false/zero configuration. The assertion checks an actual disabled-execution error; no provider request is made.

The client parses structured JSON or one JSON text block as data. It does not execute tool output as instructions. Preview cost strings are preserved rather than assumed to be JSON numbers.

The recorded run passed discovery, the three-item filter, schema inspection, preview, invalid input and disabled execution. Both independent guards reported **0 outgoing socket attempts**. Agent creation, model calls, provider data calls and paid requests were 0. Filtering alone is not presented as an authorization control.

## Authentication, costs and limits

Free source installation and local discovery/schema/preview are **not free data execution**. Real SocialMediaScraper data requests require your own account, API key and sufficient prepaid balance. Read the current official API docs and per-operation pricing before configuring execution; keep credentials outside source code. This example intentionally accepts none.

The archive embeds catalog/price snapshot `2026-11-23.2`, not a current quote or a server-enforced account spending cap. Current website schemas may retain operation labels while adding optional `x-price-version` headers or response codes. Do not infer identical current contracts from a matching label.

The local adapter has four tools. The separately documented hosted six-tool/OAuth endpoint was not exercised. This test does not establish Bedrock/AWS access, live provider availability, hosted authentication, model selection or desktop-host approval behavior. The SDK can have its own connection-recovery behavior; this example never enables provider execution and is not evidence about paid-operation retry semantics.

The example is MIT under the existing repository LICENSE. Strands and other dependencies retain their own licenses. Prepared with AI assistance and verified against the actual local stdio process; this is not official Strands/AWS certification or a request to merge a vendor adapter into the core SDK.
