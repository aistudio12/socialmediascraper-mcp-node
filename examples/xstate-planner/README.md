# XState v5: an ordered offline MCP planning workflow

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT Node example for developers who need an explicit request-planning workflow: search a bundled catalog, select and inspect an operation, then preview synthetic parameters. XState v5 invoked Promise actors perform real MCP calls. No model, customer key or paid execution actor is present. This is a public source example; `private:true` in its package manifest prevents npm publication rather than making the source private.

## Install and verify

Requires Node>=20; actual validation used Node22.22.3 on macOS arm64, XState5.33.4 and official `@modelcontextprotocol/client`2.4.0. Node20 and other platforms were not directly tested. This uses stable XState v5, not v6 alpha.

From this directory in a checkout of the repository:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node --test verify_xstate.test.mjs
```

The lock pins14 resolved packages with official registry integrity hashes. Development installation used ignore-scripts, a task-private cache and explicitly empty user/global npm configs, without any account token or global config change. Installation needs dependency network access; the subsequent state-machine verification was offline. The immutable adapter development tarball is SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; this is an existing GitHub distribution, not an npm registry publication. Validation reused an already installed adapter matching all13 archive files; it did not freshly reinstall that dependency tree.

## Use the real actors

```js
import { createActor, waitFor } from 'xstate';
import { createPlanningMachine } from './planning_machine.mjs';

const { machine } = createPlanningMachine({
  node: process.execPath,
  cli: process.env.SMS_MCP_ENTRY,
});
const actor = createActor(machine).start();
actor.send({ type: 'SEARCH', query: '', limit: 5 });
await waitFor(actor, s => s.matches('selecting'));
actor.send({ type: 'SELECT', operationId: 'tiktok_profile' });
await waitFor(actor, s => s.matches('ready'));
actor.send({ type: 'PREVIEW', parameters: { handle: 'synthetic_example' } });
await waitFor(actor, s => s.matches('planned'));
console.log(actor.getSnapshot().context.preview);
actor.stop();
```

The handle is synthetic; no real account is fetched. This example is JavaScript source, not a UI, Stately Studio upload or a hosted service.

## The state order

`idle → searching → selecting → inspecting → ready → previewing → planned`

The transitions use native XState `setup`, `fromPromise`, `assign`, `createActor`, `waitFor`, guards and `snapshot.can`. The Promise actors receive typed-by-convention input objects from state context and await actual stdio MCP tools; no fake client is injected. Each call initializes, verifies the four-tool contract, calls one of three allowed tools and closes the client in `finally`.

A PREVIEW event before inspection is ignored rather than starting a request. Invalid query limits, empty operation IDs and array parameters fail transition guards. Parameter serialization is bounded at8192 bytes and rejects non-JSON/nonfinite values; those extra guard branches are implemented, while the representative invalid-array case was the one exercised in the recorded run.

Unknown operations and invalid operation-specific nested keys are deliberately allowed to reach the MCP planner. A returned `ok:false` takes the machine to `failed`, with a generic `operation_rejected` or `preview_rejected` message. No automatic retry follows. An explicit RESTART returns failed/planned to idle, clears context and does not itself invoke another tool.

There is no EXECUTE event handler, paid actor, credentials field, execution-state transition, retry loop, pagination or top-up. Unknown events are simply not handled. State order alone is not a billing or security guarantee: the separate tool allowlist and forced subprocess environment independently limit this example to planning.

## What actually passed

Three genuine state-machine actors exercised a happy path, an unknown-operation failure with explicit restart, and invalid nested-preview parameters. The catalog count was197; the inspected schema included `handle`; the synthetic preview had `request_sent:false`. Early PREVIEW and invalid search/selection/preview events started no extra process. `snapshot.can({type:'EXECUTE'})` was false across all observed states, and sending EXECUTE after planning caused no transition/call.

Eight genuine MCP sessions initialized and closed. Parent outgoing socket attempts=0; all eight child Node socket guards=0; model/provider/paid calls=0. The recorded state histories are produced by subscriptions, not drawn to imply execution. The `deny_network.mjs` file is optional verification-only instrumentation, passed explicitly to the test.

Stopping an invoked Promise actor is not claimed to kill an arbitrary subprocess immediately. The tests stopped root actors only after the invoked operations settled and their sessions closed. Mid-call cancellation, crash recovery, persistence, Studio/Inspector UI, distributed actors, concurrent callers and production authentication were not tested or implemented. Do not interpret this example as a production orchestrator or a durable queue.

## Data and fee boundary

The local adapter advertises four tools, including execution disabled by default; this machine only allows search/inspect/preview. Every child receives an empty API key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. The separate hosted MCP has six documented tools/OAuth and was not exercised.

The197-operation catalog labelled `2026-11-23.2` and price version are fixed historical snapshots. Matching a current schema label does not imply parity; optional headers and response codes can differ. Preview prices are not live quotes or server billing caps. The planned `/v1/` URL is request metadata, not proof that a live endpoint was called or a documentation landing page. Free source/install/local preview does not make social data requests free. Real API execution requires the customer's own credentials and prepaid credits; consult the [official docs](https://socialmediascraper.org/docs/) and [current pricing](https://socialmediascraper.org/pricing/) before a separate paid integration.

Only trusted local Node/CLI executable paths should be supplied by the operator; there is no untrusted network interface here. Original source remains MIT under this repository's LICENSE; dependencies keep their own licenses. No XState endorsement, marketplace listing or maintainer approval is claimed.
