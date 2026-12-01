# APScheduler 3 finite jobs over an offline MCP planner

[SocialMediaScraper](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [Pricing](https://socialmediascraper.org/pricing/)

An MIT example for developers adding **finite local request planning** to an asyncio job workflow. Two one-shot `date` jobs run through real APScheduler **3.11.3**: a synthetic `tiktok_profile` preview and an intentionally unknown operation. It consumes real `EVENT_JOB_EXECUTED`, `EVENT_JOB_ERROR` and `EVENT_SCHEDULER_SHUTDOWN` events. Codex provided AI assistance in implementation and verification. This is an independent example, not an official integration package or a recurring scraping service.

## What it demonstrates

- `AsyncIOScheduler` shares the running asyncio loop and uses its default in-memory job store. Both explicit job IDs are recreated only within this finite demonstration. No database, event broker, cron/interval trigger, daemon, or persistent user schedule is created.
- Each job owns a genuine Python MCP SDK stdio session, discovers the fixed adapter contract, and closes its contexts before returning or raising an expected input rejection.
- The successful job calls `search_operations`, `inspect_operation` and `preview_request`. The error job calls inspect only, closes its session, then raises `PlanningRejected`; APScheduler emits an actual error event. It is not a mocked exception/event.
- After both terminal events, no jobs remain. The program requests shutdown and awaits its shutdown event before emitting JSON. `max_instances=1` is a per-job setting, **not** global serialization or a shared budget; different jobs may overlap.

## Installation

Recorded checks: CPython **3.13.5**, APScheduler **3.11.3**, tzlocal **5.4.5**, Python MCP SDK **2.3.0**, Node **22.22.3**, macOS arm64. APScheduler's master/4.x development APIs differ; this example does **not** claim 4.x compatibility. The 30-package hash lock includes compiled wheel hashes for this specific CPython/platform. Other platforms require their own verified lock.

```sh
git clone https://github.com/aistudio12/socialmediascraper-mcp-node.git
cd socialmediascraper-mcp-node/examples/apscheduler-planner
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
.venv/bin/python planner_jobs.py --node "$(command -v node)" --cli "$MCP_ENTRY"
.venv/bin/python verify.py --node "$(command -v node)" --cli "$MCP_ENTRY"
```

The adapter is an actual GitHub **development prerelease**, not an npm registry publication. Its SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Setup downloads use the network. In the recorded runtime check, the adapter's previously installed 13 archive files matched byte for byte, and existing Python MCP dependencies were reused. Only APScheduler/tzlocal were newly downloaded to an isolated two-wheel target: **84,239 bytes**, **270,812 unpacked bytes**, official SHA-256 checked, no install scripts. A new empty-environment full install is not claimed.

## Input/output and expected errors

Input parameters are fixed synthetic demo values, not real user records. The default good job uses `{"handle":"synthetic_example"}`. The returned JSON contains both job events, the three successful planning results, session counters, zero remaining jobs and `shutdown_event_observed: true`. Preview data has `request_sent: false`; generated URL/cURL text is never fetched.

The intentionally bad operation produces a scheduler error log on stderr and an `error` event with `exception_type: PlanningRejected` in JSON. This is the expected validation case, not a program crash. Test guards block attempted network sockets; they are used only by `verify.py`/the optional `--guard` argument.

## Recorded validation and limitations

The actual standalone CLI completed two real date jobs and two genuine SDK sessions, both closed, with **four planning calls** total. One executed event, one rejected-job error event and the scheduler shutdown event were observed; the memory job store was empty afterward. Python socket attempts **0**, Node child guard counts **[0,0]**, provider/model/paid calls **0**. No mock scheduler, mock MCP client, or model was used.

This does not test APScheduler 4.x, durable stores, event-broker coordination, multiple processes, repeated/retried jobs, DST/misfires, coalescing or max-instance behavior under load, crashes or forced termination. `shutdown(wait=True)` here is observed **after the tested jobs finish**; it is not a guarantee that an active asyncio job will drain after arbitrary interruption. Never share a job store between schedulers based on this example.

## API execution and costs

The adapter discovers four tools: `search_operations`, `inspect_operation`, `preview_request`, `execute_request`. These jobs use **only the first three**. Each child explicitly receives an empty API key, paid execution `false` and process budget `0`. There is no execution path in this example. Use trusted local `--node`/`--cli` executables only.

The **197-operation** catalog and price estimates are the fixed `2026-11-23.2` snapshot, not current quotes, balance reservations, or server billing caps. Current official schemas may add optional `x-price-version` and response details under the same label. Free MIT installation and offline plans **do not mean free data access**. Separately authorized real API calls require your own key, prepaid credits and applicable charges; check current [documentation](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/).

Upstream references: [APScheduler 3 user guide](https://apscheduler.readthedocs.io/en/stable/userguide.html), [AsyncIOScheduler](https://apscheduler.readthedocs.io/en/stable/modules/schedulers/asyncio.html), [Events](https://apscheduler.readthedocs.io/en/stable/modules/events.html).
