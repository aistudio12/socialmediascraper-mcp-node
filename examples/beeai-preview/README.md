# SocialMediaScraper request preview through BeeAI MCPTool

An original MIT example maintained by the SocialMediaScraper provider with AI assistance. It demonstrates a Python client using BeeAI's actual `MCPTool.run()` against the immutable, preview-only Node MCP container. It is not an official BeeAI integration or an Agent/model run.

[SocialMediaScraper website](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs) · [Pricing](https://socialmediascraper.org/pricing)

## The developer question

A tool can fail before any MCP call is sent, or it can receive an error from the server. Those are different debugging situations. This example keeps an argument-free stdio audit so a missing required field can be distinguished from an unknown operation or an operation-specific parameter error. It explicitly sets BeeAI retries to zero and checks the actual `tools/call` count.

The server has four tools and a dated 197-operation catalog. This is request planning, not a collection of real social profiles, posts, or comments. The supplied handle is synthetic, and the fixed container entrypoint rejects paid execution even if a caller supplies confirmation fields.

## Install and run

Requirements: Python 3.13, a Linux/amd64 Docker Engine, and network access for dependency installation and the first public image pull. No provider or model key, BeeAI hosting account, paid plan, or agent registration is required.

```sh
cd examples/beeai-preview
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -m pip check
docker pull ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862
.venv/bin/python smoke.py
```

Direct dependencies are pinned to `beeai-framework[mcp]==0.1.86` and `mcp==1.30.0`; compatible transitive versions can change in a fresh install. The manual CI workflow preserves its actual `pip freeze` list and argument-free audit as a 14-day artifact. This example does not install the Python SocialMediaScraper adapter into the same environment, whose MCP dependency belongs to another major version; it connects to the existing separate Node container over stdio.

## A real schema compatibility issue

The first cloud run failed before preview execution: BeeAI 0.1.86 converted the generic MCP `parameters` object into a Pydantic model that rejected the valid `parameters.handle` field as an extra input. Tool discovery and inspecting the operation succeeded, but a discovered generic preview wrapper was not usable as-is for this input. The failed run remains in the workflow history.

The example now first checks that original rejection and that it produces no `tools/call`. It then supplies two small **consumer-side subclasses** of the genuine `MCPTool`, overriding only the public `input_schema` property with explicit Pydantic models. Those models allow a parameter dictionary, require the synthetic idempotency key, and restrict `operation_id` to `tiktok_profile`. The inherited BeeAI execution, error handling, retries, and parsing are still used. Neither the installed BeeAI SDK nor the server's original schema is patched.

This deliberately tests previews for one selected operation, not 197 generated operation-specific BeeAI tools. The nested parameter dictionary preserves keys so the server can reject an unknown operation parameter. It is not an excuse to disable all validation or claim compatibility with every schema/version.

## Input and output

The genuine `MCPTool` wrappers are constructed from an initialized `mcp.ClientSession`. Their lifetime stays inside the session and transport context managers. The script calls `search_operations`, `inspect_operation`, and `preview_request` using synthetic inputs such as:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "synthetic_handle"},
  "idempotency_key": "beeai-synthetic-001"
}
```

With the default smart parsing, the output's `result` is expected to be a dictionary whose `request_sent` is the JSON boolean `false`, and whose cost fields are dated metadata. `get_text_content()` must preserve that boolean when serialized. A separate consumer-side profile wrapper with `smart_parsing=False` retains MCP text-content blocks; the consumer must parse the block's text explicitly.

The checks distinguish missing required tool-level input from server-side operation/parameter errors. `ToolRunOptions(retry_options=RetryOptions(max_retries=0))` avoids multiplying failed calls. A diagnostic `execute_request` call uses synthetic confirmation fields and must still fail with an execution-disabled error. No actual data request is intended or permitted by the fixed entrypoint.

`stdio_proxy.py` forwards unchanged JSON-RPC lines to the container and records only method/tool names in `beeai-audit.json`, never arguments or responses. It does not replace the MCP server or BeeAI SDK. The test checks the expected seven calls and container cleanup after the session closes. Generated audit files can be overwritten by another run of this example.

## Boundaries and costs

The container uses no external network, has a read-only filesystem, and drops Linux capabilities. A Python audit hook refuses external client socket connections and records attempts; it is a test diagnostic, not a production sandbox. It does not cover package downloads, Docker daemon traffic, or initial image pulling. The stdio proxy uses the local Docker CLI and is not a hosted API endpoint.

This MIT example and adapter are free. Actual social-data execution outside this preview requires a provider account, API key, and prepaid usage. A local process budget is not an account-wide billing cap. Do not treat a dated catalog or its prices as the current contract; inspect current API docs before enabling live execution in a different client.

No Agent, LLM, BeeAI platform deployment, hosted OAuth, customer data, paid social-data request, Docker Desktop GUI, or other architecture is tested. Changing the fixed image entrypoint changes its preview-only scope; this is not protection against an owner who controls the image command/filesystem.

## Read more

- [Node MCP client source and installation](https://github.com/aistudio12/socialmediascraper-mcp-node)
- [20 task-specific guides, pinned documentation snapshot](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)
- [BeeAI's official stdio example](https://github.com/i-am-bee/beeai-framework/blob/main/python/examples/tools/mcp/mcp_stdio.py)
- [BeeAI MCPTool implementation](https://github.com/i-am-bee/beeai-framework/blob/main/python/beeai_framework/tools/mcp/mcp.py)

Full MIT license in `LICENSE`. BeeAI and other dependencies retain their own licenses.
