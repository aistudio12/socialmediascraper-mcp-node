# SocialMediaScraper: an offline Haystack MCP workflow

[SocialMediaScraper](https://socialmediascraper.org/) provides authenticated social-media data APIs. This example uses its MIT Node.js MCP adapter through **real `mcp-haystack` `MCPToolset` and a Haystack `Pipeline` with `ToolInvoker`**. It needs no LLM, model key or customer API key. The pipeline is given an explicit tool call; it does not ask a model to decide what to run.

This is an example using the existing Haystack MCP integration, **not a separately published SocialMediaScraper Haystack or PyPI package**. It does not claim that Haystack's integration directory has approved or listed it.

## Tested versions

- Python **3.13.5**, macOS arm64.
- `haystack-ai==2.23.0`, `mcp-haystack==2.2.0`, `mcp==2.3.0`.
- Node **22.22.3** and the public Node adapter GitHub development package **0.1.1**. The package/SDK declares Node >=20; Node20 was not directly tested.

This exact example deliberately pins Haystack2.23. The initial run with Haystack3.5 could not import `haystack.components.tools.ToolInvoker`; this is not a claim that these snippets work with the latest major version or every MCP host. `mcp-haystack`2.2 declares Haystack >=2.23; other version combinations were not tested.

The unchanged MCP runtime reports server version0.1.0 while the metadata/documentation package is0.1.1. The original0.1.0 GitHub development tag and assets remain unchanged.

## Install in an isolated example directory

Copy `haystack_offline_preview.py` and `requirements.txt` from this folder into an empty working directory, then use a virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
```

Node/npm must already be installed. Download the exact GitHub release archive and verify it before installation:

```sh
curl --fail --location --proto '=https' --tlsv1.2 \
  --output socialmediascraper-mcp-0.1.1.tgz \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
shasum -a 256 socialmediascraper-mcp-0.1.1.tgz
```

Expected SHA-256:

```text
98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e
```

Install the archive locally with scripts disabled and empty npm configurations. This avoids using a personal npm account or global npmrc:

```sh
touch .npmrc.empty .npmrc.global.empty
npm --userconfig=./.npmrc.empty --globalconfig=./.npmrc.global.empty \
  --cache=./.npm-cache install --ignore-scripts --no-audit --no-fund \
  --no-save --package-lock=false ./socialmediascraper-mcp-0.1.1.tgz
.venv/bin/python haystack_offline_preview.py
```

The example starts `node_modules/socialmediascraper-mcp/src/cli.js` directly with Node after installation. No npm download occurs during its workflow. To use an already installed copy, set `SOCIALMEDIASCRAPER_MCP_CLI` to that real CLI file. This GitHub archive installation is separate from npm registry publication; no package-name `npx socialmediascraper-mcp` install is claimed.

## What actually runs

1. Discover the four real MCP tools: `search_operations`, `inspect_operation`, `preview_request` and `execute_request`.
2. Search the bundled catalog and inspect `tiktok_profile`'s schema.
3. Preview synthetic input `{"handle":"example"}` directly, with no network request.
4. Give a real Haystack `ToolInvoker` a manually constructed `ChatMessage`/`ToolCall` for a second preview. The pipeline receives **only the three offline tools**; paid execution is excluded.
5. Verify that an unknown input field is rejected.
6. Verify that the discoverable execution tool rejects an attempted call while this example forces execution disabled and budget zero. No customer key is provided.

The final JSON reports these checks and `llm_calls: 0`. The validation run used Python Internet-socket blocking and an independent Node provider-origin guard; both recorded zero attempted requests. The MCP client and Node server were genuine, with no mock client or mock provider replacing the workflow. This is a local functional test, not production-customer usage, a desktop-host test or a security certification.

## Snapshot and paid-data boundary

The catalog is a fixed **197-operation** snapshot labeled `2026-11-23.2`, SHA-256 `e58d0cbcded712fe170c92605f6f15e8758f7ba9efbd29e4ce11a0aaeaae0810`. A newer official OpenAPI can keep that label/count while changing fields, optional `x-price-version` headers or response codes. The adapter does not automatically refresh this catalog or enforce current service prices.

Free MIT source, installation and offline previews do **not** provide free API data. Real provider calls require a customer account/key, prepaid balance and the operation's current charges. The process-local snapshot budget is not an account-wide or server-enforced billing cap. This example deliberately keeps `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`.

The provider's hosted MCP is a separate, documented six-tool OAuth/HTTP surface; this example tests the local four-tool stdio adapter. It does not validate hosted OAuth, hosted paid queries, live billing or upstream idempotency.

[Official website](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [Operations](https://socialmediascraper.org/apis/) · [Pricing](https://socialmediascraper.org/pricing) · [GitHub development release](https://github.com/aistudio12/socialmediascraper-mcp-node/releases/tag/v0.1.1)

The example is covered by the repository's MIT license. Haystack and `mcp-haystack` retain their respective upstream licenses; the latter is Apache-2.0. No third-party implementation is copied into this example.
