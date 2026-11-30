# Linux verification of the offline planning example

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

## Scope

The repository provides a manual-only `Offline planning Linux verification` workflow. It uses a standard public-repository Ubuntu 24.04 runner, Python 3.13.5 and Node 22.22.3, with only `contents: read` permission. It does not publish packages, deploy a service, upload artifacts or use account secrets.

It checks out the immutable example source at `f68e2074cee562bf5307a8925d5a503b4fc4e06f` and downloads the existing Node development archive v0.1.1. The archive must match SHA-256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This archive is not an npm registry publication.

The Python environment is newly resolved for Linux from `requirements.in` (FastAPI 0.165.0, MCP 1.30.0, HTTPX 0.29.0 and Uvicorn 0.55.0). The job records `pip check`, installed versions and platform details. It deliberately does not use or modify the macOS-specific wheel-hash reference lock. The resolved environment belongs to this run, not every operating system or future dependency resolution.

The unchanged verifier exercises actual FastAPI ASGI and actual Uvicorn loopback HTTP, using a genuine MCP client and the Node stdio server. It checks the 197-operation snapshot, schema and synthetic request preview, input/credential-field rejection, body-size limits, concurrency and session cleanup. Python may connect only to the private test loopback address. Both Node server processes have a socket-blocking guard. The verifier requires zero external Python socket attempts, zero Node socket attempts and zero provider/model/paid calls. No execution route or customer key is configured.

Fresh setup makes dependency-download requests; this is separate from guarded runtime checks. Free MIT code and offline planning do not provide free social data. Live API execution requires the customer's API key, prepaid balance and per-operation pricing; the historical snapshot is not a live quote or account-wide spending cap.

## Run evidence

[Manual run #2 passed](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46486346616): the actual ASGI and loopback HTTP checks both returned catalog/schema/preview 200; invalid MCP and extra credential inputs 422; execution route 404; declared-length and streamed oversized requests 413; and OpenAPI 200. Each phase also completed three concurrent planning requests with one observed MCP dependency slot. Both genuine MCP sessions closed. Python recorded three allowed loopback connections and zero external socket attempts. Both Node processes recorded zero socket attempts; provider, paid and model calls were zero. The job completed in 42 seconds.

[The first run failed](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46485381605) after successful installation because Node's package self-reference selected the repository checkout rather than the temporary installed CLI. The manual workflow was corrected to use `createRequire` rooted in the installed prefix and assert the exact CLI path. No runtime, catalog, archive or test-suite implementation changed. The original failed run remains available.

The workflow used commit `7efec5f3374b6bb7a78a0d8812111bb82b3f2924`; the tested example suite remained pinned to `f68e2074cee562bf5307a8925d5a503b4fc4e06f`. The public run summary exposes its scope; full raw logs may require GitHub sign-in.

The earlier macOS experiment remains a separate test. Windows, other Python/Node versions, provider execution, hosted OAuth and cloud deployment are not established by this workflow.

## Reproduce on the recorded Linux environment

Use the six original example files from the pinned source directory above, or clone that commit and enter `examples/fastapi-planner`. Node 22.22.3 and Python 3.13.5 must already be installed. In this dedicated example directory:

```sh
python3 -m venv .venv-linux
.venv-linux/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
PIP_CONFIG_FILE=/dev/null .venv-linux/bin/python -m pip install \
  --index-url https://pypi.org/simple --only-binary=:all: --no-cache-dir --no-compile \
  -r requirements.in
.venv-linux/bin/python -m pip check

curl --fail --location --proto '=https' --tlsv1.2 \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz \
  --output socialmediascraper-mcp-0.1.1.tgz
echo '98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e  socialmediascraper-mcp-0.1.1.tgz' | sha256sum --check --strict
MCP_PREFIX="$PWD/.node-planner"
mkdir -p "$MCP_PREFIX"
: > .npm-user-empty
: > .npm-global-empty
env -u NPM_TOKEN -u NODE_AUTH_TOKEN npm install --prefix "$MCP_PREFIX" \
  --userconfig "$PWD/.npm-user-empty" --globalconfig "$PWD/.npm-global-empty" \
  --registry https://registry.npmjs.org/ --ignore-scripts --no-audit --no-fund \
  "$PWD/socialmediascraper-mcp-0.1.1.tgz"
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
test "$MCP_ENTRY" = "$MCP_PREFIX/node_modules/socialmediascraper-mcp/src/cli.js"
PYTHONDONTWRITEBYTECODE=1 .venv-linux/bin/python verify_api.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

These commands mirror the successful workflow with a project-local prefix. They do not read or modify global npm configuration. `verify_api.py` forces the server's execution setting to false, process budget to zero and key to empty. Dependency resolution is a setup network activity; runtime requests are guarded separately. This is an example, not a production HTTP service or a claim of live data correctness.

## Installed versions observed in run #2

This is the recorded Linux resolution, not a cryptographic wheel-hash lock or a universal platform guarantee. The existing macOS lock is unchanged.

```text
annotated-doc==0.0.7
annotated-types==0.8.0
anyio==4.16.0
attrs==26.1.0
certifi==2026.11.20
cffi==2.1.1
click==8.5.1
cryptography==50.0.2
fastapi==0.165.0
h11==0.16.0
httpcore==1.0.9
httpx==0.29.0
httpx-sse==0.4.3
idna==3.20
jsonschema==4.26.0
jsonschema-specifications==2025.9.1
mcp==1.30.0
opentelemetry-api==1.45.2
pycparser==3.12
pydantic==2.14.4
pydantic-settings==2.16.3
pydantic_core==2.50.5
PyJWT==2.15.1
python-dotenv==1.2.4
python-multipart==0.0.34
referencing==0.37.0
rpds-py==2026.9.1
sse-starlette==3.7.1
starlette==1.10.0
typing-inspection==0.4.5
typing_extensions==4.16.0
uvicorn==0.55.0
```
