# mcp-use client: inspect social-data requests before allowing execution

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example uses **Python mcp-use1.7.1's MCPClient directly**, without MCPAgent or an LLM. It connects to SocialMediaScraper's existing native Node.js adapter over local stdio. It is useful for testing the request-planning boundary of a social-data workflow before introducing a model, API key or paid data execution.

## Prerequisites and installation

Actually verified on Python **3.13.5**, **mcp-use1.7.1**, **MCP1.30.0**, httpx0.29.0, Pydantic2.14.4 and Node.js **22.22.3**. Complete pinned wheel requirements and SHA-256 hashes are in `requirements.lock`. This example does not claim compatibility with every mcp-use release, Python version or desktop host. The adapter declares Node>=20; Node20 was not directly tested.

Download all five files to a new project directory, then install the GitHub development archive and isolated Python dependencies:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
```

The existing archive's SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is a **GitHub development prerelease, not npm registry publication**. Package metadata0.1.1 and the unchanged server runtime0.1.0 are separate versions. Our SDK run reused the previously installed, byte-verified archive; it did not repeat a fresh empty-dependency npm installation.

Setup contacts GitHub/npm/PyPI. Those downloads are separate from the offline MCP test. The Python environment resolved 67 wheels (~17.2MB archives), without optional model-provider/search/E2B extras. The required transitive LangChain infrastructure was installed, but no chat-model implementation, credential or model call was used. Our retained archives plus private environment were ~78.3MB after removing only rebuildable installation bytecode; source, locks and test evidence were retained.

## Run a real guarded stdio session

```sh
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_no_network.py \
  --node "$NODE_EXECUTABLE" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

`verify_no_network.py` rejects outgoing Python sockets before importing the real mcp-use library. The Node preload rejects outgoing child-process sockets. These guards do not emulate MCP, replace server responses or modify the transport: the actual MCPClient starts the real Node CLI and exchanges protocol messages over stdio.

The client sets `MCP_USE_ANONYMIZED_TELEMETRY=false` **before importing mcp_use**. Its configuration uses only a local `command`/`args`, explicit `auth: None`, no provider key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. This does not authenticate or bypass a protected remote endpoint; no remote endpoint is configured. A 60-second deadline bounds the example and `close_all_sessions()` runs in `finally`.

## Actual input/output checks

1. `create_session` and `list_tools` discover exactly four local tools: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`.
2. `search_operations` reads the embedded **197-operation fixed catalog**; `inspect_operation(tiktok_profile)` returns the `handle` input schema.
3. `preview_request` uses **synthetic** handle `example_creator` and an explicit idempotency label. Its real result is checked for `request_sent=false`.
4. Adding `unexpected_field` is rejected as an actual tool error.
5. A confirmation-bearing `execute_request` remains refused by false/zero process configuration. Confirmation is not permission to override that configuration.

The client reads `structuredContent` or one JSON text content block as data; it never executes tool output as instructions. The preview's cost is preserved in its supplied string representation.

The verified run returned `catalog_operations:197`, `discovery_passed:true`, `inspection_passed:true`, `preview_request_sent:false`, `invalid_input_rejected:true`, and `execution_disabled:true`. Both independent guards reported **0 outgoing socket attempts**; model/provider/paid calls were0. MCPAgent selection, hosted OAuth, desktop-host approval UI and live data execution were not tested.

## Authentication, pricing and limitations

Free source installation and local planning are **not free data execution**. Actual SocialMediaScraper data requests require your own account, API key and sufficient prepaid balance. Review the official API docs and current per-operation prices before enabling execution. This example accepts no credential and never demonstrates a live profile response.

The archive embeds snapshot `2026-11-23.2`. It is not a live price quote or a server-enforced account spending cap. Current website schemas may retain the same operation labels while adding optional `x-price-version` headers or response codes. Do not infer byte identity or universal compatibility from a matching label.

The local adapter exposes four tools. The separately documented hosted endpoint has six tools/OAuth and was not exercised here. Connection, non-JSON response, schema mismatch and timeout errors remain visible; there is no automatic retry loop that could silently repeat paid work.

The example is MIT under the existing repository license. mcp-use and its dependencies retain their own licenses. This is an author-maintained client example, not a claim that the server is implemented using mcp-use or officially certified. Prepared with AI assistance and verified against the actual local stdio process.
