# Agent Framework: call the MCP component before adding an Agent

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example uses **Microsoft Agent Framework's actual MCPStdioTool component** to inspect and preview a social-data request. It does not create an Agent, configure a model or execute a provider data query. It is useful for checking a creator-research request contract and SDK error handling before introducing model-driven selection.

## Exact versions and minimal dependencies

Actually verified with **agent-framework-core 1.26.0**, **MCP 2.3.0**, **tenacity 9.2.1**, **Python 3.13.5** and the existing native Node adapter on **Node 22.22.3**. The full 34-wheel lock with SHA-256 hashes is included. Other versions, an Agent loop, hosted OAuth and desktop clients were not tested. The adapter declares Node >=20; Node 20 was not directly tested.

The first minimal core+MCP environment failed at context entry because MCP subscription recovery also needed `tenacity`. This dependency is declared in core's `all` extra, but installing `all` would bring unrelated providers and integrations. The corrected example pins just the required packages, including tenacity within the declared `>=9.1.4,<10` range. It does not install model-provider extras or model weights.

Download all five example files into a fresh directory:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix; print(sys.prefix)'
.venv/bin/python -m pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
```

Keep the lexical `.venv/bin/python` path when installing packages; resolving that interpreter symlink before invoking pip can select system Python instead. The prefix check makes an unintended global interpreter fail before installation.

The GitHub development archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is **not npm registry publication**. Package metadata 0.1.1 and the unchanged server runtime 0.1.0 are distinct versions. Our component test reused the previously installed, byte-verified archive; it did not repeat a fresh empty-dependency npm installation.

Setup uses GitHub/npm/PyPI network downloads. The pinned Python wheel archives total approximately 10.3MB, separately from the offline protocol test. The final verification ran in the task's private environment with no model provider or credential. Its actual missing-dependency failure and corrected-run evidence were retained.

## Run the real component

```sh
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_no_network.py \
  --node "$NODE_EXECUTABLE" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

`verify_no_network.py` rejects outgoing Python sockets before importing the actual library. The independent Node preload rejects outgoing child-process sockets. These guards do not emulate MCP or replace returned tool data. The component owns a real local stdio process inside its async context; a 60-second outer deadline bounds the example and per-request timeout is 20 seconds.

The program disables OpenTelemetry SDK/exporters, loads tools without loading prompts, supplies no API key, and explicitly configures:

```text
SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false
SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0
```

## Actual input/output and exception checks

1. Inspect the component's real `.functions`: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`.
2. `call_tool('search_operations', limit=1)` reads the **197-operation fixed catalog**.
3. `call_tool('inspect_operation', operation_id='tiktok_profile')` returns the input schema, including `handle`.
4. `call_tool('preview_request', ...)` uses **synthetic** handle `example_creator` and an explicit idempotency label. The actual content is parsed as JSON and checked for `request_sent=false`.
5. A nested `unexpected_field` produces a schema error. In this pinned component, the actual MCP error becomes **`ToolExecutionException`**. The example catches that specific exception and verifies the schema-error message; unrelated errors fail the run.

The default successful result parser returned text content carrying JSON. The example accepts that documented content list or a string, requires exactly one JSON object, and never executes tool output as instructions.

The final recorded result was four loaded functions, 197 catalog operations, schema/preview/error PASS, and **0 Python/Node outgoing socket attempts**. Agent creation, model calls, provider data calls and paid requests were 0. The execution function was loaded as metadata but never invoked, and no Agent was given the catalog. This does not validate an Agent's approval or selection behavior.

## API authentication, costs and limits

Free local installation/discovery/schema/preview is **not free data execution**. Actual SocialMediaScraper provider requests require your own account, API key and sufficient prepaid balance. Read current official operation docs and prices before enabling execution; keep credentials outside source code. This example accepts none and presents no live profile output.

The archive embeds catalog/price snapshot `2026-11-23.2`, not a live quote or a server-enforced account spending cap. Current website schemas may retain labels while adding optional `x-price-version` headers or response codes. Matching operation labels do not establish identical current contracts.

The local adapter exposes four tools. The separately documented hosted six-tool/OAuth endpoint was not exercised here. Agent/model orchestration, human-approval UI, hosted authentication, live provider availability and paid-operation retry semantics remain outside this component check. The framework can perform connection recovery; this disabled-execution example is not a billing-retry test.

Example source and verification guard: MIT under the existing repository LICENSE. Dependencies retain their own licenses. Prepared with AI assistance and validated against the actual local component/process. This is an author-maintained example, not an official Microsoft integration or core contribution.
