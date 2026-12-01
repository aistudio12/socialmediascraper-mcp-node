# From genuine MCP plans to HTTPX request objects, with no provider HTTP

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

An MIT example for Python developers checking how an API request plan becomes HTTPX query parameters and JSON bytes. It uses a **real MCP client and real HTTPX**, then an explicitly **synthetic, in-memory `MockTransport` response**. It is not a live API/authentication test or a data-collection client. Codex provided AI assistance in development and verification.

## How it works

1. One owned Python MCP SDK stdio session discovers four tools, then inspects/previews two fixed synthetic cases: `tiktok_profile` (GET) and `facebook_adlibrary_search_ads_post` (POST). That is four real planning calls, not mocked MCP results. Both SDK contexts close before HTTPX serialization starts.
2. `build_preview_request()` accepts the fixed origin, HTTPS, supported method/path and an explicitly unsent plan. It builds an HTTPX `Request`, preserving the GET query and POST object shape. It does not fetch the URL.
3. `demonstrate()` creates **only** a `Client(transport=MockTransport(...), trust_env=False, follow_redirects=False)`. Its two `send()` calls go into the local handler, never the service. The handler returns invented `synthetic_transport_response: true` objects, not SocialMediaScraper response data.
4. Assertions check Unicode/ampersand round-tripping in GET, an empty GET body, a POST JSON boolean and media type, no Authorization header, nine rejected plan envelopes causing no extra transport calls, and HTTPX client closure.

The mock host string is the real API origin because it comes from a genuine offline plan; there is no DNS lookup, TLS handshake or provider HTTP. Do **not** replace the mock transport with a default transport and call `send()` based on this example. The reusable builder itself only constructs a request object; separately executing one would require independent authorization and the current API contract.

## Install and run

Recorded environment: CPython **3.13.5**, **HTTPX 0.29.0**, Python **MCP SDK 1.30.0**, Node **22.22.3**, macOS arm64. This is the installed `httpx` package, **not `httpx2`/`hip`**, and this example does not claim Python MCP SDK 2.3.0 testing. The 29-package hash lock is a dependency subset of the existing verified task environment; compiled hashes are specific to this CPython/platform.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/httpx-plan-serialization
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.lock

TASK_DIR="$(mktemp -d)"
touch "$TASK_DIR/user.npmrc" "$TASK_DIR/global.npmrc"
export NPM_CONFIG_USERCONFIG="$TASK_DIR/user.npmrc"
export NPM_CONFIG_GLOBALCONFIG="$TASK_DIR/global.npmrc"
export NPM_CONFIG_CACHE="$TASK_DIR/cache"
export NPM_CONFIG_REGISTRY=https://registry.npmjs.org/
MCP_PREFIX="$TASK_DIR/adapter"
npm install --prefix "$MCP_PREFIX" --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
.venv/bin/python verify.py --node "$(command -v node)" --cli "$MCP_ENTRY"
.venv/bin/python serialize_plans.py --node "$(command -v node)" --cli "$MCP_ENTRY"
```

The adapter is the actual GitHub **development prerelease**, not an npm registry publication. Archive SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Recorded checks reused the existing task Python environment and previously installed adapter after matching all 13 archive files byte for byte. **No new clean dependency installation is claimed**, and no dependencies were newly downloaded for this example. Setup installation still uses network downloads, distinct from runtime provider access.

## Synthetic input and output

GET input is `{"handle":"synthetic example & Ω"}`. POST input is `{"query":"synthetic Ω & example","trim":true,"search_type":"keyword_exact_phrase"}`. These are invented test values, not real profiles, advertisements or customer data.

The final JSON explicitly identifies `MockTransport, memory only`, two captured mock requests and two synthetic responses. It also reports `provider_data_request_sent: false`, nine invalid envelopes rejected without transport, and `httpx_client_closed: true`. It does not return or claim real API records. Generated `/v1/...` URLs are plan metadata, not verified working website landing pages.

## Validation and limits

The actual standalone program was run through `verify.py` with a minimal task environment. A test-only Python socket guard and optional Node socket guard both observed **zero attempts**. The one MCP session closed before serialization, all four planning calls succeeded, and HTTPX serialized both real plan outputs through the fixed mock. Provider/model/paid calls: zero.

This validates the tested serialization and ownership path, not live service availability, authentication, transport retries, redirects, HTTP/2, TLS, other platforms or versions. The local plan-envelope checks are example constraints, not a complete security review. No claims are made about compatibility with `httpx2`, `hip`, hosted MCP OAuth or the current API response schema.

## API boundaries and charges

The adapter discovers `search_operations`, `inspect_operation`, `preview_request`, `execute_request`. This example uses only inspect/preview; it never invokes execution. Each child has an empty key, paid execution explicitly `false`, and process budget `0`. `--node` and `--cli` must point to trusted local executables.

The bundled **197-operation** catalog and estimates are the fixed `2026-11-23.2` snapshot, not current quotes, reservations or server-enforced billing caps. Current official schemas may add optional `x-price-version` and response details under the same label. Free MIT source and offline planning **do not include free data access**. Separately authorized real data requires your own key, prepaid credits and applicable charges; read current [docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before choosing to execute anything.

Upstream: [HTTPX transports](https://www.python-httpx.org/advanced/transports/) and [request/client API](https://www.python-httpx.org/api/).
