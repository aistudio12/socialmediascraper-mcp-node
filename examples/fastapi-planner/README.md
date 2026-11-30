# FastAPI: a local planning-only HTTP facade over a real MCP session

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example exposes three **local** FastAPI endpoints for reading a fixed social-data operation catalog, inspecting a schema and previewing a request. FastAPI's lifespan starts and closes a genuine Node MCP process. It is an author-maintained source example, not an endpoint deployed on the official website or a cloud service, and it does not expose paid execution.

## Installation and platform scope

Actually checked on **CPython 3.13.5/macOS arm64**, **FastAPI 0.165.0**, **MCP 1.30.0**, **HTTPX 0.29.0**, **Uvicorn 0.55.0**, and **Node 22.22.3**. The included 32-package hash lock selects wheels for that recorded Python/platform combination. It is not a universal Linux/Windows lock. On another platform, use `requirements.in` as the direct-version reference and generate your platform's dependency/hash lock; that resolution and runtime were not tested here.

Download all six files in this directory into a fresh folder. On the recorded platform:

```sh
npm install --ignore-scripts --no-audit --no-fund \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
.venv/bin/python -m pip install --no-cache-dir --no-compile --require-hashes -r requirements.lock
MCP_NODE_EXECUTABLE="$(command -v node)"
MCP_CLI_PATH="$(node -p 'require("path").join(require("path").dirname(require.resolve("socialmediascraper-mcp")),"cli.js")')"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_api.py \
  --node "$MCP_NODE_EXECUTABLE" --cli "$MCP_CLI_PATH" --guard "$PWD/deny_network.mjs"
```

The Node archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is an existing public GitHub development archive, **not npm registry publication**. Metadata version 0.1.1 and unchanged MCP runtime 0.1.0 are separate; these example files are newer source and are not inside the immutable archive.

Fresh setup downloads dependencies. The actual experiment created a fresh minimal private Python environment from 32 already downloaded, SHA-verified official wheels, passed `pip check`, and reused the previously installed, byte-verified Node archive. It downloaded no new dependency or model weights. The new Python environment contains no mcp-agent, SciPy or scikit-learn requirement. Installation and protocol execution are separate scopes.

## Subsequent Linux verification

The same immutable example suite subsequently passed on a standard **Ubuntu 24.04 x86_64** runner with Python 3.13.5 and Node 22.22.3. It resolved a separate 32-package Linux environment from the four direct versions, leaving the macOS wheel-hash lock unchanged. Actual ASGI and Uvicorn loopback checks, two genuine MCP sessions, input/body limits and zero external/provider/model/paid runtime calls were verified. [Linux installation, full scope and first-run correction](LINUX_VERIFICATION.md) · [Successful manual run](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46486346616). This does not establish Windows or other-version compatibility.

## Serve the local example

The same factory can be served with the already installed Uvicorn:

```sh
env MCP_NODE_EXECUTABLE="$MCP_NODE_EXECUTABLE" MCP_CLI_PATH="$MCP_CLI_PATH" \
  MCP_GUARD_PATH="$PWD/deny_network.mjs" PYTHONDONTWRITEBYTECODE=1 \
  OTEL_SDK_DISABLED=true FASTAPI_OTEL_AUTO_CONFIGURE=false \
  .venv/bin/uvicorn offline_api:from_environment --factory --host 127.0.0.1 --port 8765 --no-access-log
```

The CLI factory launch was also run separately on an OS-assigned loopback port, returned HTTP 200 for the 197-operation catalog, and shut down gracefully with zero Node socket attempts. This uses Uvicorn directly to avoid adding broader CLI extras to the existing dependency set. It binds localhost, not a public interface. In another terminal:

```sh
curl 'http://127.0.0.1:8765/operations?limit=1'
curl 'http://127.0.0.1:8765/operations/tiktok_profile'
curl 'http://127.0.0.1:8765/preview' \
  -H 'Content-Type: application/json' \
  -d '{"operation_id":"tiktok_profile","parameters":{"handle":"example_creator"},"idempotency_key":"fastapi-synthetic-001"}'
```

`example_creator` is **synthetic input**, not a fetched live profile. Preview returns `request_sent=false`. The generated `/openapi.json` describes exactly the three planning paths and links the official API documentation. The default Swagger page is available as framework documentation, but a complete browser/Swagger UI workflow was not tested.

## What actually ran

`verify_api.py` first drives the real application through HTTPX's ASGI transport and explicit lifespan, then starts a real Uvicorn server on an OS-assigned private loopback port and repeats the checks using actual HTTP. Neither the framework nor MCP client/server responses are mocked.

Both paths verified:

| Check | Observed result |
| --- | --- |
| Catalog /schema /synthetic preview | HTTP 200; 197-operation catalog; preview sends no data request |
| Unknown nested operation input | HTTP 422 preserving the genuine MCP input error |
| Extra credential field /invalid limit | HTTP 422; validation response omits raw input values |
| `/execute` | HTTP 404; no execution route |
| Oversized body with Content-Length and streamed chunks | HTTP 413; native 32KiB body-byte limit |
| Generated OpenAPI | HTTP 200; only the three planning paths |
| Three concurrent planning requests | All succeed; shared yielding dependency observes maximum one in-flight use |
| Lifespan teardown | Two MCP sessions started and both closed; session cleared |

The test records exactly three allowed Python loopback connections, zero external socket attempts and two Node processes each reporting zero outgoing attempts. It does **not** claim zero networking: the real HTTP test intentionally connects to its own private server. Model calls, provider calls and paid calls were zero. No cloud deployment or multi-worker performance test is claimed.

The dependency limit is per process, not a distributed quota or a provider-enforced spending cap. Request validation omits the raw `input` field; this is not a general secret scrubber or a security audit. The example does not implement production authentication, multi-tenant policy, persistent job queues or a public hosted service.

## Credentials, fees and limits

The API accepts no provider credential field, routes only three fixed tool names, and supplies the child process an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. The separately advertised MCP `execute_request` tool is not an HTTP route and is never invoked in these checks.

Free code installation/discovery/schema/preview **does not include free API data**. Actual provider requests through separately enabled clients require the customer's account/key, prepaid balance and current per-operation charges. Keep keys outside source and consult the current official docs/pricing above.

The embedded `2026-11-23.2` catalog/price label is a historical snapshot, not a live price or availability guarantee. Current schemas may retain operation labels while adding optional `x-price-version` or response codes. This example does not exercise hosted six-tool OAuth, model selection/approval, live data delivery or paid retries.

Original source and guards: MIT under the repository license; dependencies retain their own licenses. AI-assisted implementation, tests and documentation for the authorized project maintainer. No FastAPI affiliation, upstream approval, personal human-review attestation or production-user claim.
