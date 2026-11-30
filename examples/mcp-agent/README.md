# mcp-agent: route an offline social-research request without an LLM

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

Actually verified in the pinned private environment: the Agent exposed exactly `socialmediascraper_search_operations`, `socialmediascraper_inspect_operation` and `socialmediascraper_preview_request`. Catalog/schema/synthetic-preview/invalid-input checks passed, no LLM was attached, and independent Python/Node guards each recorded zero outgoing socket attempts. Model, provider and paid calls were zero. The full installation also passed `pip check`.

This original MIT example configures a genuine mcp-agent `MCPApp` and `Agent`, without attaching an LLM, to inspect a request contract and preview synthetic creator input through a local stdio server. It demonstrates the framework's server configuration, namespaced tool routing and error-result handling before introducing model-driven tool selection. It does not generate analysis or fetch live profile data.

## Isolated installation

Pinned experiment: `mcp-agent==0.2.6`, `mcp==1.30.0`, Python 3.13.5 and Node 22.22.3. The complete lock contains 81 packages with official wheel SHA-256 hashes. No provider extra or model weights are requested. The framework's own base dependencies include SciPy, scikit-learn, NumPy and telemetry packages; those are dependency overhead, not evidence of model execution. This pairing is separate from examples pinned to MCP 2.x.

Download all five files in this example directory into a fresh folder:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
.venv/bin/python -m pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
NODE_EXECUTABLE="$(command -v node)"
MCP_ENTRY="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_no_network.py \
  --node "$NODE_EXECUTABLE" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

Keep the lexical `.venv/bin/python` interpreter path when invoking pip. Setup downloads dependencies; the subsequent verification run blocks outgoing sockets. The archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This is an existing public GitHub development archive, not an npm registry package. Package metadata 0.1.1 and unchanged runtime 0.1.0 are distinct. The component experiment reuses the already installed, byte-verified archive, rather than claiming a fresh empty-dependency npm installation.

## Planning-only routing

The program explicitly constructs settings, disables usage telemetry/OpenTelemetry and logging transports, supplies no model/provider configurations or credentials, and uses the asyncio engine. It does not load a user-supplied YAML settings path. The child MCP process gets an empty key and:

```text
SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false
SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0
```

The adapter has four tools. The `socialmediascraper` server's `allowed_tools` selects only `search_operations`, `inspect_operation` and `preview_request` for this Agent. The example reads the actual namespaced names returned by the framework before routing calls, rather than guessing a separator or relying on an unqualified tool name.

The three planning tools read a fixed 197-operation catalog, inspect `tiktok_profile`'s `handle` schema and preview synthetic `example_creator` input with `request_sent=false`. The program also checks an invalid nested field's actual error result. `execute_request` is not invoked. Filtering tool exposure is not proof that every host's direct-call path enforces authorization; server-side execution remains disabled independently.

## Authentication, fees and limits

Free source installation and offline planning do not include free API data. Actual provider calls require a customer's own account, key and prepaid balance, with per-operation charges. Read current official documentation and pricing before enabling execution, and keep secrets outside source.

The embedded `2026-11-23.2` catalog/price snapshot is historical metadata, not a live quote, availability guarantee or account-wide billing cap. Current official schemas may retain labels while adding optional `x-price-version` headers or response codes. No model-driven selection, human-approval UI, live provider call, paid retry behavior or separately documented hosted six-tool OAuth endpoint is validated by this example.

The Python and Node verification guards block outgoing sockets independently while leaving real stdio protocol exchange intact. They do not mock the framework, replace server responses or interpret tool output as instructions. The example uses a 60-second outer deadline and 20-second server read timeout.

Original example and guards: MIT under the repository license. Dependencies retain their own licenses. AI-assisted implementation and documentation; no upstream affiliation, approval, personal human-review attestation or production-user claim.
