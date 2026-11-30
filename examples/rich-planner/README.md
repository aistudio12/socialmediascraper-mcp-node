# Rich terminal lifecycle for a real local MCP request preview

[SocialMediaScraper](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

An MIT terminal example: Rich `Live`, `Table`, `Panel` and `Text` show the lifecycle of a genuine stdio MCP planning session on **stderr**, while **stdout** contains exactly one JSON result for scripts. It uses no LLM. Codex provided AI assistance in developing and verifying this example. This is not an official Rich integration package or a data proxy.

Use it when you want a human-readable terminal view while piping a reproducible API request plan to another local program. The example discovers the fixed adapter's tools, searches its catalog, inspects a selected operation, and previews synthetic parameters. All three calls share one owned SDK session, and both SDK contexts close before final JSON output. A rejected tool stops the next step.

## Prerequisites and installation

Recorded environment: CPython **3.13.5**, Rich **15.0.0**, Python MCP SDK **2.3.0**, Node **22.22.3**, macOS arm64. The hash lock contains the 32-package dependency subset for Rich and MCP from the previously verified task environment. Compiled wheel hashes are specific to that CPython/platform; no Windows/Linux/Python-other-version installation claim is made. Installation was **not repeated** for this example: the existing task environment was reused with exact installed versions checked, and no dependencies were newly downloaded.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/rich-planner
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
.venv/bin/python planner.py --node "$(command -v node)" --cli "$MCP_ENTRY" > plan.json
```

The adapter is a real GitHub **development prerelease**, not an npm registry publication. Its archive SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. This example's runtime checks reused a previously installed copy after comparing all **13 archive files** byte for byte. Setup downloads use the network; that is separate from API data execution.

## Terminal and machine output

- A TTY on stderr gets Rich's actual live display; a pipe receives the final frame without live animation. Explicit refreshes avoid a background animation thread. `NO_COLOR=1` disables colors; it does not remove terminal cursor controls. `--json-only` suppresses all human Rich output.
- Operation IDs render as literal `Text`, not Rich markup. The footer includes an OSC-8 website link in capable terminals and the plain website URL for other terminals.
- `stdout` is a single JSON object after session closure, even when stderr is a pseudo-terminal. `--parameters` accepts a synthetic JSON object up to 8 KiB. Default input is `{"handle":"synthetic_example"}` for `tiktok_profile`, not a real collected profile.

```sh
.venv/bin/python planner.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --operation tiktok_profile --parameters '{"handle":"synthetic_example"}' --json-only
.venv/bin/python verify.py --node "$(command -v node)" --cli "$MCP_ENTRY"
```

Successful results have `session_closed_before_output: true`, `provider_data_request_sent: false`, and three tool results; the preview has `request_sent: false`. Generated URL/cURL text is never fetched. Unknown operations stop after the rejected inspect call. Exit status is 0 for success, 2 for local or tool input rejection, and 1 for an unexpected local failure. Error responses avoid echoing invalid parameter input.

## What was tested

The actual CLI ran in plain pipe mode, OS pseudo-terminal stderr mode, and `--json-only` mode, plus an unknown-operation rejection. These created **four genuine MCP sessions**, all closed before JSON, with **11 tool calls** total (3+3+3+2). Five malformed/non-object/non-finite/oversized JSON inputs failed before spawning a child. Test-only Python and Node guards recorded zero socket attempts. Provider/model/paid calls: zero.

The first pseudo-terminal test harness waited for process exit before reading its terminal, causing buffer backpressure after the MCP child had exited. The corrected harness drains the terminal concurrently, kills/reaps on timeout, and all final cases pass. This was a test-harness correction, not a production cancellation guarantee. No crash/kill/disconnect/load behavior, other OS, physical interactive terminal, hosted OAuth, or model integration was tested.

## API boundaries and costs

The Node adapter exposes four tools: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`. This CLI calls only the first three. Every child explicitly has an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`; there is no execution command. `--node` and `--cli` must point to trusted local executables, not arbitrary downloads or untrusted executables.

The **197-operation** catalog and displayed estimates are a fixed `2026-11-23.2` snapshot, not current quotes, reservations, or server billing limits. Current official schemas can add optional `x-price-version` and response details under the same label. Free MIT installation and offline planning **do not mean free data access**. Separately authorized real data requires your own key, prepaid credits, and applicable charges. Check current [documentation](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/).

Rich API references: [Live display](https://rich.readthedocs.io/en/stable/live.html), [Console](https://rich.readthedocs.io/en/stable/console.html), [Tables](https://rich.readthedocs.io/en/stable/tables.html).
