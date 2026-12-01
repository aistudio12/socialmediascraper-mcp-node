# Inspected API schemas: local error pointers, then the MCP semantic check

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

MIT example for Python developers building a request editor or batch preflight. It uses real `jsonschema` validation against schemas returned by a genuine local MCP client. **Core-schema success is not execution authorization and does not cover adapter-specific alternative-required metadata.** Codex supplied AI assistance in implementation, documentation and verification.

## A useful disagreement

The real `tiktok_profile` input schema accepts `{}` under its core keywords because `handle` and `user_id` are individually optional. The inspected `required_any_of` metadata separately requires at least one of them. This example intentionally demonstrates that **jsonschema accepts that empty object, while the real MCP preview rejects it**. It does not silently convert extensions into a new schema or pretend the two validators are equivalent.

A form can use local error paths for quick feedback, then ask the adapter to validate and prepare a plan. Local checks never enable execution, provide a key or approve a price.

## What runs

One Python MCP SDK stdio session discovers four actual tools and inspects two real schemas: GET `tiktok_profile` and POST `facebook_adlibrary_search_ads_post`. Seven clearly synthetic input cases are validated in memory with an explicitly selected `Draft202012Validator`, after `check_schema()` succeeds. Reports contain the validation keyword, instance JSON Pointer and schema JSON Pointer, rather than copying input values into error messages.

Four type/unknown-property/enum failures are not sent to preview. Two valid synthetic inputs produce real unsent GET/POST previews. A third preview intentionally probes the empty-object alternative-required mismatch and returns an MCP error. Total: two inspections and three preview calls; the session closes before the final report.

Example local error: integer `handle` produces `instance_pointer: /handle`, `schema_pointer: /properties/handle/type`, `keyword: type`. String `trim: "true"` is not converted to boolean. A separate explicitly synthetic property named `a/b~c` verifies JSON Pointer escaping to `/a~1b~0c`. No collected profile, advertisement or customer response is used.

## Install and verify

Recorded: CPython3.13.5, jsonschema4.26.0, Python MCP SDK1.30.0, Node22.22.3, macOS arm64. The29-package hash lock is the previously verified dependency subset of a retained Python environment; compiled hashes target this interpreter/platform. Resolve an appropriate lock on a different platform. No new dependency downloads or clean reinstall were performed for this example.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/jsonschema-preview-preflight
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
.venv/bin/python schema_preflight.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard deny_network.mjs
```

The Node archive is an actual GitHub **development prerelease**, not an npm registry publication. SHA-256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. The retained prefix was previously matched byte for byte against all 13 archive files. Setup downloads are distinct from runtime provider access. Use trusted executable paths.

## Actual checks and limits

`verify.py` ran one actual session/five tool calls. It checked all seven core-schema outcomes, relevant keyword/pointer fields, no mutation of the input values, real GET/POST previews, actual adapter rejection of the alternative-required case, the closed SDK context, the pointer-escaping fixture and two external-reference rejection policies. Parent Python and child Node socket guards each observed zero attempts. See `runtime-validation.json`.

A separate standalone CLI run produced parseable JSON with the same seven observations, two unsent plans and real alternative-required refusal, then closed its session; its child socket guard was zero. Combined scope: **two real sessions/ten planning calls; provider/model/paid calls zero**. The runtime-validation JSON records the verifier session only; the standalone CLI is separate evidence, not silently included in its session count.

The example explicitly selects Draft 2020-12; it does not infer every schema dialect. It supports the tested inline schema subset and does not claim complete OpenAPI validation or schema/adapter equivalence. No `FormatChecker` is configured, so format annotations are not asserted. It rejects external `$ref`/`$dynamicRef` strings before validator creation; the tested cases require no external resource retrieval. This is an example restriction, not a general sandbox, security audit or remote-reference resolver. SDK result errors can be non-JSON, so the intentional refusal is checked through `isError`, without assuming an error payload shape.

## API and billing boundaries

The adapter exposes `search_operations`, `inspect_operation`, `preview_request`, `execute_request`; this example invokes inspect and preview only. Every child has an empty key, paid execution explicitly false and process budget 0. No model is configured. Hosted OAuth, live API authentication, data delivery, current availability and paid execution were not tested.

The bundled 197-operation catalog/estimates are fixed snapshot `2026-11-23.2`, not live quotes, credit reservations or server-enforced billing caps. Current schemas may add optional `x-price-version` and response details under the same label. Free MIT installation and offline planning **do not include free data access**. Separately authorized real execution requires your own API key, prepaid credits and applicable charges; consult current [docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/). Generated API URLs remain unsent metadata, not verified website landing pages.

Upstream: [jsonschema validation](https://python-jsonschema.readthedocs.io/en/stable/validate/) and [reference handling](https://python-jsonschema.readthedocs.io/en/stable/referencing/).
