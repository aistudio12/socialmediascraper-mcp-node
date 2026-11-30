# Zod: validate planning envelopes before spawning an MCP client

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

An original MIT JavaScript example using **Zod4.6.7** to validate untrusted JSON planning commands before a real local MCP process is started. It demonstrates a concrete boundary: a structurally valid command is not necessarily a valid operation-specific API request. The first layer is Zod; the second is the adapter's genuine schema/preview tool. No LLM, customer key or paid data request is required. Public source; `private:true` prevents accidental npm publication.

## Install and run

Recorded environment: Zod4.6.7, official MCP client2.4.0 and Node22.22.3/macOS arm64. The example declares Node>=20; Node20, other OSes and TypeScript compile-time inference were not directly tested. This uses the installed package on plain Node, not Zod's monorepo development toolchain.

From this example directory in a repository checkout:

```sh
npm ci --ignore-scripts --no-audit --no-fund
MCP_PREFIX="$PWD/.mcp-runtime"
mkdir -p "$MCP_PREFIX"
npm --prefix "$MCP_PREFIX" install --ignore-scripts --no-audit --no-fund https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
SMS_MCP_ENTRY="$MCP_ENTRY" node --test verify_zod.test.mjs
printf '%s' '{"tool":"preview_request","arguments":{"operation_id":"tiktok_profile","parameters":{"handle":"synthetic_example"}}}' | SMS_MCP_ENTRY="$MCP_ENTRY" SMS_MCP_GUARD="$PWD/deny_network.mjs" node planner_cli.mjs
```

The handle is explicitly synthetic. The successful preview prints JSON containing `request_sent:false`; it plans a URL/cost snapshot rather than fetching a real account. Installation/setup downloads packages. Runtime validation reused an installed adapter matching all13 public archive files, not a freshly installed adapter dependency tree. The development archive SHA256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; this is an existing GitHub release, not an npm registry publication.

## The Zod boundary

`PlanningCommand` is a `z.discriminatedUnion('tool', ...)` with exactly three branches. Both envelope and argument objects use `z.strictObject`, because ordinary `z.object` strips unknown keys by default. The schema uses no coercion: string `"5"` fails numeric limit validation instead of silently changing meaning.

- `search_operations`: query up to200 characters, integer limit1–25. Query/limit default to empty/5 when omitted inside an explicit arguments object.
- `inspect_operation`: operation ID1–100 characters.
- `preview_request`: operation ID plus a string-keyed record of finite JSON values through `z.json()`. The local adapter still validates operation-specific keys and required alternatives.

There is no `execute_request` discriminator. Unknown top-level/string argument keys, missing fields, arrays in place of a parameter object, functions and nonfinite numbers fail before MCP startup. The caller cannot supply a binary path or API key in the JSON envelope. Trusted host setup supplies the local executable path separately.

`safeParse` errors return only issue codes/paths, without raw values or full Zod error messages. A successful envelope is forwarded to an actual stdio MCP session: initialize, verify the four-tool contract, call one of the three allowlisted planning tools, then close. The wrapper labels results `stage:'envelope'` or `stage:'mcp'`, so a nested-parameter MCP rejection cannot be misreported as a Zod rejection or a successful API request.

For example, `{"tool":"search_operations","arguments":{"limit":"5"}}` is an envelope error and spawns0 processes. A syntactically valid preview containing an invented operation parameter passes the generic JSON envelope, reaches `preview_request`, and returns `ok:false` at the MCP layer. This is not automatic schema conversion or validation of all197 API operations by Zod.

## Actual validation

The real test rejected ten invalid envelopes before any MCP session. Defaults were verified without coercion. Six genuine library MCP sessions then started and closed: catalog197, filtered `tiktok`28, operation inspection, synthetic preview, invalid nested parameter and unknown operation. All six child socket guards recorded0; the test process recorded0 outgoing socket attempts.

The actual stdin CLI separately completed one genuine synthetic preview with exit0 and `request_sent:false`; its parent guard recorded0. The CLI's child counter is captured internally and not exported by that interface, so the six asserted child-counter values belong to the library test, not to seven exposed counters. Malformed JSON and8193-byte stdin input each exited2 without echoing raw input. Model/provider/paid calls=0.

CLI stdin is capped at8192 bytes; malformed JSON is rejected before host setup or MCP initialization. CLI exit0 means successful local planning,2 means input/planning rejection, and1 means unexpected local protocol/setup failure. The library API itself does not impose a transport-size/depth or concurrency bound and is not a safe HTTP service. No performance, load, TypeScript inference, production-host or multi-user claims are made.

## Authentication, fees and limitations

Every child receives an empty API key, paid execution false and process budget0. The underlying adapter advertises four local tools; the wrapper permits only the three planning tools. The separate hosted service's six documented tools/OAuth were not tested. There is no model integration or generated-output quality test.

The197-operation catalog labelled `2026-11-23.2` and price version are historical snapshots, not current pricing or availability guarantees. Matching a live schema label does not establish parity: optional headers/response codes may differ. Estimates and process-local budgets are not provider-enforced account-wide spending caps. Planned `/v1/` URLs are request metadata, not proof of API execution or documentation landing pages. No automatic retry, pagination or top-up occurs.

**Free MIT source/install/local planning does not include free social data.** Live calls need the customer's own SocialMediaScraper credentials, prepaid credits and per-operation charges. Consult official docs/pricing before a separate paid execution implementation. Use synthetic input and trusted local executable paths; never paste secrets. Original example code retains the repository MIT license; Zod/MCP dependencies keep their licenses. No Zod endorsement or ecosystem-directory approval is claimed.
