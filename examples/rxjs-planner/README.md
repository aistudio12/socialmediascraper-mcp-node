# RxJS: cold, bounded, serial local MCP planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

Original MIT source for developers composing social-research API request plans. A genuine RxJS Observable lazily runs bounded search/inspect/preview batches through the official MCP client. It does not fetch profiles, execute paid API operations or use an LLM. This is a source example, not a separately published RxJS integration package.

## Install and run

Recorded environment: RxJS7.8.2, MCP client2.4.0, Node22.22.3/macOS arm64. This package declares Node>=20; Node20, other runtimes, browsers and operating systems were not directly tested.

From this directory in a checkout:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node --import ./deny_network.mjs verify_rxjs.mjs
SMS_MCP_ENTRY="$MCP_ENTRY" SMS_MCP_GUARD="$PWD/deny_network.mjs" node --import ./deny_network.mjs run.mjs
```

Setup downloads software. The guards block outgoing sockets during verification/local planning and preserve protocol stdout; they are test aids, not an operating-system sandbox. The fixed GitHub development archive has SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; it is not an npm registry publication. Verification reused an installed adapter matching all13 archive files, rather than a fresh empty-machine installation. This example's15 locked dependencies were installed separately with scripts disabled and official metadata/integrity checks.

## Native Observable behavior

```js
import {lastValueFrom, toArray} from 'rxjs';
import {createPlanner} from './planner.mjs';
const {plan$} = createPlanner({node: process.execPath, cli: process.env.SMS_MCP_ENTRY});
const result = await lastValueFrom(plan$([
  {kind: 'search', query: 'tiktok'},
  {kind: 'inspect', operation_id: 'tiktok_profile'},
  {kind: 'preview', operation_id: 'tiktok_profile', parameters: {handle: 'synthetic_example'}},
]).pipe(toArray()));
```

The example uses real `defer`, `from` and `concatMap`. Creation snapshots JSON-shaped input but opens no process. Subscription validates the **entire batch** before its first side effect. The batch is1–8 steps and at most8192 encoded bytes; it is not an unbounded event stream or a backpressure implementation. Unknown step kinds (including execution), extra fields, invalid IDs, non-object parameters, non-finite numbers and non-JSON values are rejected locally.

`concatMap` awaits each genuine MCP Promise. That Promise includes `client.close()` in its `finally`, so one step's session closes before its value is emitted and the next queued step starts. There is no async cleanup hidden inside an RxJS `finalize` callback. Each accepted step owns one actual stdio context; no fake client or tool responses are supplied.

`run.mjs` subscribes once to a synthetic search/inspect/preview batch and prints rows plus diagnostic counts. The search finds local metadata (tiktok subset28), inspection returns the input schema and preview includes `request_sent:false`. `synthetic_example` is intentionally not a real account lookup. The main suite's empty search returns the complete historical catalog197.

Operation-specific constraints remain in the MCP. An invented nested parameter or unknown operation returns a genuine rejection, mapped to `PlanningError` code `operation_rejected`; the Observable errors and does not start later queued steps. A locally invalid batch uses `invalid_batch` before any process. `materialize()` appears only in verification to inspect error notifications; normal application code must handle errors. `toArray()` rejects on error and does not return a partially successful array, although earlier values may already have reached a streaming subscriber.

**Cold is not cached.** A new subscription reexecutes the batch. There is no `retry`, `repeat`, automatic resubscription, polling, pagination or top-up. Deliberate reuse/resubscription is the caller's decision. Unsubscribing from a Promise-backed Observable does not abort an already running MCP operation; no cancellation/deadline/forced-process-kill guarantee is implemented or tested.

## Actual recorded checks

The real suite checked lazy creation, mutation-safe input snapshot, ordered outputs, cleanup before each successful emission, `take(0)` with no process, six invalid batches with no additional process, and a genuine operation error that stopped the third queued step. An unknown operation was also a real MCP error. Six sessions started/closed, four successful steps emitted, two operation errors occurred, maximum parallelism1 and active count0 at completion. The parent guard and all six child guards recorded0 outgoing attempts.

The unchanged public `run.mjs` CLI was separately executed: exit0, three ordered rows, preview `request_sent:false`, three sessions started/closed and maximum parallelism1. Its parent guard and three child guards separately recorded0. These are two independent runs, not a single six- or nine-session test. Model/provider/paid calls were0.

No browser UI, hosted endpoint, durable workflow store, load behavior, mid-call cancellation, transport-crash recovery or other-platform client was tested. The input-size cap is not a general resource-exhaustion defense. No RxJS endorsement, core PR or marketplace approval is claimed. Original source retains this repository's MIT license; RxJS/MCP dependencies retain their own licenses.

## Authentication, cost and snapshots

The local adapter advertises four tools, while the pipeline allowlists only search/inspect/preview. Each child receives an empty SocialMediaScraper key, paid execution false and process budget0. Hosted MCP's six documented tools/OAuth were not exercised.

The197-operation catalog labelled `2026-11-23.2` and price data are historical snapshots. A current schema can share the label while differing in optional `x-price-version` headers/response codes. Estimates/process-local budgets are neither live quotes nor provider-enforced/account-wide billing caps. Planned `/v1/` URLs are metadata, not proof of real API execution or documentation landing pages.

**Free MIT installation and local planning do not include free API data.** Live execution requires the customer's own SocialMediaScraper account/key, prepaid credits and per-operation charges. Check the current official documentation/pricing linked above before a separately authorized live flow.
