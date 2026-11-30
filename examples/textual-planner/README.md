# A Textual terminal UI for offline SocialMediaScraper request planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT example is a real Textual `App` with query, operation-ID and synthetic-handle inputs; three planning buttons; a native official-site `Link`; status text; and a read-only JSON `TextArea`. Each button opens a genuine MCP stdio session, uses a fixed planning-tool name and closes its session before returning the result. There is no model, credential input or paid-execution button.

## Installation and recorded scope

Actually checked: **Textual 8.2.8, MCP 2.3.0, CPython 3.13.5/macOS arm64 and Node 22.22.3**. The 36-package wheel-hash lock selects this Python/platform combination, not universal Linux/Windows wheels. Other platforms, terminal emulators and framework versions were not tested. `requirements.in` records direct pins for separate environment resolution.

Download these six files into a dedicated folder. With Python and Node already installed:

```sh
curl --fail --location --proto '=https' --tlsv1.2 \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz \
  --output socialmediascraper-mcp-0.1.1.tgz
echo '98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e  socialmediascraper-mcp-0.1.1.tgz' | shasum -a 256 -c -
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
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
PIP_CONFIG_FILE=/dev/null .venv/bin/python -m pip install \
  --index-url https://pypi.org/simple --only-binary=:all: --require-hashes \
  --no-cache-dir --no-compile -r requirements.lock
.venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_textual.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The Node archive is an existing GitHub **development release v0.1.1**, not an npm registry publication. Metadata is 0.1.1 while unchanged runtime metadata reports 0.1.0. These new example source files are separate from the immutable archive.

The recorded experiment created a fresh private Python environment, checked all 36 official wheel hashes, reused 33 task-cache wheels and downloaded three (826,326 bytes). `pip check` passed; task footprint was about 47.6MB. It reused the existing isolated Node installation after all 13 package files matched the public archive's verified contents. This does not claim fresh Node dependency installation in this run. Setup downloads are separate from runtime counts.

## Running and testing

To launch the provided terminal entry point:

```sh
.venv/bin/python planning_tui.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs"
```

That standalone interactive terminal command was not independently exercised. The actual recorded check used Textual's native `App.run_test(size=(120,40))` and `Pilot` headless mode, which mounts real widgets and dispatches their keyboard/mouse messages. It is not an assertion of every terminal emulator, desktop client or accessibility workflow.

The verifier clicked the Search, Inspect and Preview buttons, typed a catalog query using `Pilot.press`, replaced the operation ID through keyboard selection, and parsed JSON from the actual output `TextArea.text`. Responses were not mocked.

| Native UI operation | Observed output |
| --- | --- |
| Search with empty query | Bundled catalog `total:197` |
| Type `tiktok`, then Search | Nonempty matching subset |
| Inspect `tiktok_profile` | Actual input schema contains `handle` |
| Preview synthetic `example_creator` | `request_sent:false`; no profile fetched |
| Replace operation with `not_an_operation`, then Inspect | Explicit local MCP error displayed |

Exactly three buttons were present, output was read-only, and buttons returned to enabled state after each completed operation. The app's native official-site `Link.url` was checked; it was not clicked in the headless run because it would launch an external browser. Normal completion closed five genuine MCP sessions. All five exited Node processes reported zero network-guard attempts; Python observed zero socket attempts. Model/provider/paid calls were zero, and `execute_request` was never called.

The first test-harness attempt treated `Ctrl+A` as select-all. Actual Textual Input bindings map it to Home; the probe was corrected to `Home`, `Shift+End`, `Backspace`. The app itself was unchanged. That earlier probe completed four offline MCP sessions before failing its keyboard-value assertion; the complete corrected run passed all five operations. The application catches local adapter exceptions into a generic UI error and performs no automatic retry. Mid-call cancellation, process crashes and every error type were not tested.

## Tools, credentials and fees

The buttons map only to `search_operations`, `inspect_operation` and `preview_request`. Every independently launched server receives execution `false`, process budget `0` and an empty API key. The raw adapter separately advertises `execute_request`; selecting tools in this UI is not authorization for it. The optional network guards are verification aids rather than a general sandbox. Do not put secrets in query/handle fields; this app accepts no credential configuration.

This UI is intentionally narrow: the preview form supplies a synthetic `handle` for compatible profile schemas. Inspect an operation first; operations requiring URLs, IDs or other fields will produce validation errors and need a different caller rather than guessed fields. Input lengths are bounded by the displayed controls, while actual operation validation remains in the MCP adapter.

The bundled 197-operation catalog is the historical `2026-11-23.2` snapshot, not a live quote, availability or data-quality guarantee. Free MIT installation and offline planning do not include free SocialMediaScraper data. Real data requires **the customer's own account/key, prepaid credits and current per-operation fees** through a separate authorized execution path. Snapshot process budgets are not provider-enforced or account-wide caps; consult the official [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before live requests.

No hosted service, hosted OAuth, model-selected tools or production authentication was tested. This is an original independent Textual app example, not framework endorsement or a published Textual plugin. Prepared with AI assistance for the authorized publisher; existing runtime/catalog/licenses and development release remain unchanged.
