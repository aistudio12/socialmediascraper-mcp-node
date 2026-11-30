# FastMCP client: inspect and preview SocialMediaScraper requests over stdio

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing)

This example is for developers building an MCP host or testing a local adapter before connecting a model. It uses the real FastMCP **client-only** distribution to discover the four tools of our Node adapter, search the fixed operation catalog, inspect a schema, validate a synthetic request and verify that paid execution remains disabled. No model is instantiated and no provider API key is needed.

The adapter is not a FastMCP server implementation. It uses the official TypeScript MCP SDK; FastMCP is the Python client in this example. This is an independent compatibility example, not a FastMCP certification, core integration or hosted-service/OAuth test.

## Install the actual source release

Requirements: Python ≥3.11 and Node ≥20. Tested here on Python 3.13.5/macOS arm64 and Node 22.22.3; other operating systems and Node 20 itself were not directly tested.

Create a new, empty example project, then install our explicit GitHub **development release** tarball. This command does not use an unverified npm package-name installation:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The tarball SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Its package version is 0.1.1; its unchanged MCP runtime still advertises 0.1.0. We do not claim that our adapter is published to the npm registry or PyPI. The third-party FastMCP client is installed from PyPI.

Run from that project directory with the downloaded example files:

```sh
.venv/bin/python offline_client.py \
  --node node \
  --cli node_modules/socialmediascraper-mcp/src/cli.js
```

Use an absolute `--node` executable if `node` on your PATH is older than the required version. The example launches the installed JavaScript file directly, so npm registry/cache activity is separated from the stdio workflow.

For a stricter local verification run, the supplied optional preload denies all outgoing sockets in the adapter process:

```sh
.venv/bin/python offline_client.py \
  --node node \
  --cli node_modules/socialmediascraper-mcp/src/cli.js \
  --guard deny_network.mjs
```

The guard reports only its blocked-connection count to stderr, keeping MCP protocol stdout separate. It is a local test aid, not a remote sandbox or an assurance about an unrelated managed host.

## What runs

The client opens an explicit `StdioTransport` and closes it after the async context (`keep_alive=False`). It passes only the exact paid-disabled settings `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`, in addition to FastMCP's documented base environment allowlist. It does not forward keys, a `.env` file or arbitrary environment variables.

1. `list_tools()` must discover `search_operations`, `inspect_operation`, `preview_request` and `execute_request`.
2. The catalog search must report 197 dated operations with `request_sent: false`.
3. Schema inspection must expose the real `tiktok_profile` input schema.
4. A synthetic `example_creator` profile request is validated and previewed. No profile is fetched.
5. An extra undeclared parameter must produce a tool error.
6. A deliberately confirmed execution call must still fail because process-level paid execution is disabled. The test has no key, uses a zero budget and performs no provider call.

FastMCP converts tool results into structured Python values, but the example deliberately reads `structured_content` or the adapter's JSON text, checks `is_error`, and never executes returned text. `raise_on_error=False` is used for the two expected error results. Keep the execution tool out of a model-facing tool allowlist when adapting this example to an agent.

## Costs, metadata and limits

Free MIT client/adapter installation and offline planning do not make the data API free. Separate real data access requires the customer's own key, prepaid balance and approval for operation/parameters/cost. Do not paste a key into tool arguments, source code, logs or a community post.

The bundled catalog is snapshot `2026-11-23.2`. Status and price fields are dated documentation metadata, not current offers or live-provider verification by this example. Check current [OpenAPI](https://socialmediascraper.org/openapi.json) and pricing before separately enabling any data request. The local adapter has per-call confirmation gates and an estimated process budget; it is not a server-enforced billing cap, and restarting the process resets its local budget accounting.

No retries, pagination, hosted OAuth authorization, model calls or desktop-host compatibility are established here. Installing the client/release requires ordinary setup-network access; the offline stdio test is a separate phase.

## Validation status

On 2026-11-30 the actual `fastmcp-slim[client]==4.2.6` client with `mcp==2.3.0` passed the six checks above against the already installed exact GitHub-release CLI. Independent Python-client socket blocking and the supplied Node preload each recorded **0 network attempts**; model/provider/paid calls were **0**. Setup downloaded official, SHA-verified dependencies before the runtime phase. The client exchange was not mocked. No FastMCP server, agent/model, desktop UI, hosted OAuth flow or live data request was tested.

## License and maintenance

MIT. Copyright (c) 2026 SocialMediaScraper. See the parent repository license. We maintain the adapter and this example; AI assistance was used to prepare the example and its documentation. Product support and current service information: [SocialMediaScraper](https://socialmediascraper.org/).
