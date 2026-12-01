# D3 metadata QA before visualization: real MCP catalog to JSON and CSV

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

MIT source example for a developer preparing API-catalog metadata for downstream visualization. It uses **real `d3-array` and `d3-dsv`** with a genuine MCP SDK stdio session. It does not draw a chart, call pandas/Polars, retrieve user data or infer current prices. Codex supplied AI assistance in implementation, documentation and verification.

## Data path

1. A single owned stdio session discovers the four actual adapter tools. Two `search_operations` calls read the 197-operation bundled catalog using offsets 0/100 and limit 100. Two `inspect_operation` calls read schemas for `tiktok_profile` and `facebook_adlibrary_search_ads_post`. One `preview_request` prepares a GET using the invented handle `synthetic D3 Ω & example`. These are five genuine local tool calls, not mocked responses.
2. The SDK session closes before transformation returns. `normalizeCatalog()` produces an explicit seven-column row shape: operation id, HTTP method, JSON-encoded platform tags, summary, nullable decimal-string snapshot price, nullable snapshot status and specification version. It rejects duplicate ids, unexpected methods and non-string/non-null prices rather than silently coercing them.
3. `d3-array.flatRollup` counts operations by method; normal filtering selects POST ids. The actual fixed snapshot contains GET 194 and POST 3. These are metadata counts, not request or usage statistics. Price strings are preserved and never summed or presented as current quotes.
4. Inspected schema properties normalize to named rows with explicit type arrays, required/nullable/has-default booleans and default values. `false` and 0 remain values. This inspects only two operations/15 parameters and does not resolve `$ref`, `anyOf` or alternative required-field groups.
5. `d3-dsv.csvFormat` exports catalog rows with explicit column order, and `csvParse` verifies row/column shape. JSON output rejects nonfinite numbers, BigInt and undefined. CSV represents null as empty text, whereas JSON keeps null; the example explicitly tests that difference.

## Install and run

Recorded environment: Node 22.22.3, `d3-array 3.2.5`, `d3-dsv 3.0.2`, official MCP client 2.4.0, macOS arm64. The source has an exact npm lock for 20 packages. This example does not require Python, a model key, browser or GPU. Use trusted paths for local executables.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/d3-catalog-qa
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

npm ci --ignore-scripts --no-audit --no-fund
node --import ./deny_network.mjs verify.mjs "$(command -v node)" "$MCP_ENTRY"
node --import ./deny_network.mjs catalog_qa.mjs "$(command -v node)" "$MCP_ENTRY" \
  "$PWD/deny_network.mjs" > catalog-qa.json
```

The adapter is the actual GitHub **development prerelease**, not an npm registry publication. Archive SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Recorded runs reused its existing installed prefix previously matched against all 13 archive files. The D3/client example dependencies were newly installed into an isolated task directory using empty user/global npm configs, official registry and `--ignore-scripts`. No global npm credentials/config were read or changed. Setup downloads need network; runtime checks use socket guards.

## What was actually verified

The verifier ran one real session/five tool calls. It checked 197 unique catalog ids, grouped totals, all 197 CSV summaries round-tripping, the inspected parameter count, the unsent GET preview, child socket guard zero and actual SDK closure. Explicitly **synthetic local fixtures** cover comma/quote/newline/Unicode CSV fields, missing prices, nullable booleans and default false/zero. Five invalid strict-JSON values plus duplicate catalog ids and an invalid numeric price are rejected before further SDK calls.

A separate standalone CLI run parsed the generated JSON, confirmed 197 rows/15 parameters and a closed session, and observed both parent/child guards zero. Combined scope: **two actual sessions/ten planning calls; provider/model/paid calls zero**. `runtime-validation.json` records only the verifier session; the independent CLI check is separate evidence. No generated profile/post/ad response is claimed.

Dependency preflight initially found missing registry size metadata for two old transitive packages. Its size assertion failed, and the initial shell command was not fail-fast, so the task-local install still ran. The subsequent review confirmed all 20 lock integrities against official metadata and measured the installed modules plus task cache at approximately 29 MiB, below the 100 MiB working budget. No complete advance size estimate is claimed; the failure was retained in the local evidence.

## Limits and charges

This is preprocessing/serialization, **not an SVG/browser visualization, DataFrame library integration, complete JSON-Schema resolver, execution client, benchmark or live API verification**. CSV fields remain strings; null/empty-string identity is not preserved by CSV. It is not a spreadsheet formula sanitizer for arbitrary untrusted data. The fixed catalog shape and the two inspected schemas are the tested contract; malformed or future metadata may be rejected.

Child execution is independently configured with an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. Only search, inspect and preview are invoked, never execute. Socket guards are test controls, not a full sandbox/security audit. The adapter exposes four tools, distinct from the hosted MCP interface; hosted OAuth was not tested.

The bundled 197-operation catalog and estimates are historical snapshot `2026-11-23.2`, not live availability, current quotes, credit reservations or server-enforced spending caps. Current schemas can add optional `x-price-version` and response details under the same label. Free MIT installation/offline planning **does not include free data execution**. Separately authorized actual requests require your own API key, prepaid credits and applicable charges; consult current [docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/). Generated API URLs are unsent metadata, not verified website landing pages.

Upstream: [D3 grouping](https://d3js.org/d3-array/group) and [DSV formatting](https://d3js.org/d3-dsv).
