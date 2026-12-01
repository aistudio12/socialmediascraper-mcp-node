# A finite offline MCP batch: JSONL results, tqdm progress on stderr

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

MIT source example for a developer preparing several social-data request plans before deciding whether to authorize data access. **This is not a data scraper, a PyPI plugin, or a live API response test.** Codex supplied AI assistance in implementation and verification.

## What the progress means

Three fixed **synthetic** inputs are processed in order: a GET `tiktok_profile` with a Unicode/ampersand handle, an intentionally unknown operation, then POST `facebook_adlibrary_search_ads_post` with a real JSON boolean. The code opens one real Python MCP SDK stdio session, discovers four actual tools, and calls inspect/preview on the local Node adapter. MCP results are not mocked.

`tqdm(total=3, file=sys.stderr)` counts **attempted plans**, including rejection. It does not count downloaded profiles, successful HTTP requests, paid operations, or billable usage. `set_postfix()` separates preview and rejection counts. Every result and a final summary go to JSONL stdout and are flushed individually; redirecting stdout keeps terminal progress out of machine-readable output. There is no fabricated API response payload.

Normal mode: 3 attempted, 2 previews, 1 rejected, 0 unattempted; **5 actual MCP tool calls**. `--stop-on-error`: 2 attempted, 1 preview, 1 rejected, **1 unattempted**, and 3 actual tool calls. The bar closes at 2/3 rather than falsely reporting full completion. Both SDK contexts close before the summary is emitted, including the early-break path. Unexpected transport/programming failures propagate; the program does not pretend a partially written file is complete.

## Install and use

Recorded: CPython3.13.5, tqdm4.70.1, Python MCP SDK1.30.0, Node22.22.3, macOS arm64. The 30-package hash lock reuses the previously verified Python dependency subset and adds one verified official tqdm wheel (80,199 bytes). Its compiled hashes target this platform/interpreter; resolve an appropriate lock for another platform. No clean reinstall of that retained environment is claimed.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/tqdm-batch-planner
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
EXAMPLE_NODE="$(command -v node)" EXAMPLE_CLI="$MCP_ENTRY" .venv/bin/python verify.py
.venv/bin/python batch_preview.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard deny_network.mjs > plans.jsonl
# Optional: stop after the deliberately invalid second input; leave third unattempted.
.venv/bin/python batch_preview.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard deny_network.mjs --stop-on-error > partial-plans.jsonl
```

The Node artifact is an actual GitHub **development prerelease**, not an npm registry publication. SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. The recorded run reused its existing installed prefix after all **13 archive files matched byte for byte**. Setup downloads need network; runtime planning does not need provider access. Use trusted executable paths and do not put a real key into this example.

## Recorded validation

`verify.py` ran two real stdio sessions: normal and early-stop. It asserted parseable JSONL, correct counters, real GET/POST preview methods, POST `trim: true`, explicit unattempted work, progress closure, and SDK context closure. The parent Python network guard and both child Node guards observed zero attempts. The standalone CLI was then run with separately redirected stdout/stderr: four parseable JSONL records, a completed 3/3 bar on stderr, and child guard zero. Combined: **3 real sessions, 13 tool calls, 0 provider/model/paid calls**. See `runtime-validation.json` for the two verifier runs; the standalone CLI check is reported here separately, not silently folded into its totals.

This covers the fixed finite input list and asyncio/macOS environment. It does not verify Trio, Windows console behavior, async progress maps, restart/resume, persistent queues, mid-flight cancellation, long-running jobs, remote MCP, hosted OAuth, actual API authentication, or live data. The finite early-break case is not a claim about cancellation of an active request. No sleeping or fake progress is used.

## Costs, authentication and fixed catalog

The adapter exposes `search_operations`, `inspect_operation`, `preview_request`, `execute_request`; this example only uses inspect/preview. It explicitly supplies an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`; execution is never invoked. The optional Node socket guard rejects outgoing network in the child.

The bundled197-operation `2026-11-23.2` catalog/estimates are a **fixed snapshot**, not current prices, reservations or server-enforced spending caps. Current schemas can add optional `x-price-version` or response details under the same label. Generated `/v1/...` URLs are unsent plan metadata, not checked website landing pages. Free MIT code/offline planning does **not** include free data execution. Separately authorized real data requires your own API key, prepaid credits and applicable charges; consult current [docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/).

Upstream: [tqdm manual](https://tqdm.github.io/docs/tqdm/) and [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk).
