# SocialMediaScraper MCP — native Node.js adapter

[SocialMediaScraper](https://socialmediascraper.org/) provides the data API used by this MIT native Node.js adapter. Source is public at [aistudio12/socialmediascraper-mcp-node](https://github.com/aistudio12/socialmediascraper-mcp-node). Version 0.1.1 changes packaging metadata and documentation only; the original 0.1.0 GitHub development release remains separate and unchanged.

Registry availability is separate from source or a development release. This 0.1.1 package was prepared as a local release candidate on 2026-11-30; check the [npm package page](https://www.npmjs.com/package/socialmediascraper-mcp) for actual published versions before using a registry installation. That page or a prior 404 does not reserve a name or prove this candidate has been published.

This MIT-licensed adapter exposes four MCP tools to a local MCP host using the official TypeScript MCP SDK v2.4.0. Runtime code is native JavaScript/Node.js: it does not launch Python, install a Python client, or proxy commands through a shell. The bundled, versioned catalog contains 197 SocialMediaScraper customer operations across public profiles, posts, comments, transcripts and other social research workflows. Account/internal endpoints are excluded.

The adapter code is free. **SocialMediaScraper data requests require your own customer API key and prepaid balance; per-operation charges apply.** Open source adapter code does not make the hosted service or its data free. Catalog statuses and prices are historical metadata, not proof of live service availability or a live quote.

## Requirements and local installation

This package and the installed official SDK v2.4.0 declare Node.js **>=20**. Tested here on Node 22.22.3; Node 20 itself and desktop MCP host apps have not been tested. No global installs are required.

From the source directory:

```sh
npm ci --ignore-scripts
npm test
npm pack --ignore-scripts
```

To install the prepared tarball in a local host project:

```sh
npm install --ignore-scripts /absolute/path/socialmediascraper-mcp-0.1.1.tgz
```

Configure an MCP host to launch the local installed CLI with a Node >=20 executable:

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "/absolute/path/to/node",
      "args": ["/absolute/path/to/project/node_modules/socialmediascraper-mcp/src/cli.js"]
    }
  }
}
```

Replace paths with actual local paths. Default configuration is offline; no key is needed for discovery, inspection or preview. The CLI's stdout contains MCP protocol messages only. There are no install hooks, telemetry, automatic catalog refreshes or outgoing API calls on startup.

## Four tools

| Tool | Behavior |
| --- | --- |
| `search_operations` | Offline query/platform search with bounded local pagination; returns snapshot prices and statuses. |
| `inspect_operation` | Offline JSON schema, alternative required fields, price version and pagination field documentation. |
| `preview_request` | Offline parameter validation, URL/body and exact snapshot USD estimate. Accepts a decimal-string optional estimate ceiling and request count, but sends no request and enforces no billing cap. |
| `execute_request` | Optional single paid API request, requiring all operator and per-call gates below. |

Example offline preview arguments:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example"},
  "idempotency_key": "research-profile-001",
  "request_count": 1,
  "max_total_usd": "0.01"
}
```

Use `inspect_operation` to obtain the actual schema. Query fields are not coerced; POST requests use a validated JSON body. Unknown fields, unsafe credentials/headers, nonfinite numbers and credential-bearing URLs are rejected. Parameters have a 64 KiB serialized limit and 20-level nesting limit. `request_count` in preview is an estimate multiplier, never an execution loop.

Source metadata has `channelId` in six YouTube alternative-field groups, while their actual query schemas use `channel_id`. The adapter resolves camelCase metadata to the existing snake_case schema field only when that field exists, and inspection exposes both normalized and original groups. It does not mutate the pinned source catalog or invent a new API parameter.

## Explicitly enabling real paid execution

Keep execution disabled until the operator has verified current pricing and the end user has approved the operation, parameters and cost. Configure secrets through your MCP host's secure environment mechanism; never put a key in tool arguments, command-line arguments, source, prompts or logs.

Required process environment settings:

- `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=true` — exact lowercase string; defaults disabled.
- `SOCIALMEDIASCRAPER_API_KEY` — the customer's secret API key, obtained directly from SocialMediaScraper.
- `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD` — a positive decimal USD estimate ceiling, e.g. `0.01`; defaults `0`.

Each execution additionally needs `confirm_paid_request: true`, `confirmed_unit_usd` as a decimal string equal to the preview's snapshot unit price, `confirmed_price_version` equal to that preview's price version, validated `parameters` and a fresh `idempotency_key`. Confirmation defaults false. A model setting the boolean is not independent proof of human consent; host operators must enforce approval for paid tools. The tool's annotations flag its side effects, but annotations are not access controls.

Example execution structure, after separately obtaining approval for a current preview:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "example"},
  "idempotency_key": "approved-profile-001",
  "confirmed_unit_usd": "0.002444000",
  "confirmed_price_version": "2026-11-23.retail-1",
  "confirm_paid_request": true
}
```

These price values are from the bundled snapshot and are illustrative, not a current offer. The request sends only the documented key and idempotency headers; it does not invent a server-enforced price-lock header. There is no OAuth callback implementation: this local adapter authenticates API requests with a customer key.

## Transport, reservation and billing limits

Execution sends exactly one native HTTPS request to **https://socialmediascraper.org/v1/**. The caller cannot select a base URL, alternate host, headers or method. No redirects are followed, including redirects to another path on the same site. TLS certificate validation uses Node defaults. No automatic retries, pagination, credential refresh, balance top-up or fallback service exists. Responses are bounded to 2 MiB; compressed responses are rejected. The entire transport has a 45-second deadline including connection and response reading. Response JSON is untrusted data, never executable instructions.

USD arithmetic uses 9-decimal integer units. Before any network await, a synchronous ledger atomically reserves the snapshot unit price for the API key and records the idempotency key. Concurrent calls cannot race past that local reservation. A repeated key is blocked in the same adapter instance. Reservations remain consumed after HTTP errors, redirects, timeout, malformed/oversized data and unknown outcomes. Check upstream request status before authorizing another attempt; a failure can still be charged. At 100,000 remembered attempts per key, the adapter stops accepting further attempts in that instance.

**This is a conservative process/adapter-instance snapshot estimate, not a hard server billing cap.** The standalone CLI uses one adapter instance. Restarting it, creating another factory instance, running multiple workers or using other clients creates independent ledgers. Price changes, upstream billing semantics and other spending are outside this ledger. Customer-approved live pricing, server-side balance controls and spending monitoring remain necessary. No live balance or request-status lookup is performed automatically. Idempotency is sent upstream, but this package does not claim to have tested upstream idempotency or exact billing behavior.

## Verification and publication status

24 Node tests cover the 197 schema/price snapshots, parameter validation, exact arithmetic, concurrent reservations, duplicate attempts, opt-in/confirmation failures, bounded mocked HTTPS, redirect refusal, deadline, response truncation and redaction. A genuine SDK v2 client launches the genuine SDK v2 server over stdio, lists all four tools, calls offline tools, verifies disabled execution and performs an enabled execution through a **test-only HTTPS mock**. The mock is excluded from the npm tarball. No real paid API query or desktop-host end-to-end test has been performed.

See [PROVENANCE.json](PROVENANCE.json), [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md) and [PUBLICATION_STATUS.md](PUBLICATION_STATUS.md). Source repository: https://github.com/aistudio12/socialmediascraper-mcp-node . Repository availability alone does not establish npm registry availability. After a version is actually listed, a registry install is `npm install --ignore-scripts socialmediascraper-mcp@0.1.1`; until then use the verified local tarball or source instructions above. The existing Python implementation is a source reference, not the runtime dependency: https://github.com/aistudio12/socialmediascraper-mcp .

Official SDK dependencies have their own licenses (SDK v2 Apache-2.0); this project's source and copied SocialMediaScraper catalog are MIT. npm resolves dependency licenses with their respective packages.

## Source snapshot and package identity

The unchanged catalog is a fixed 197-operation snapshot labeled `2026-11-23.2` (SHA-256 `e58d0cbcded712fe170c92605f6f15e8758f7ba9efbd29e4ce11a0aaeaae0810`). A later official schema can retain the same label and operation count while changing fields, optional `x-price-version` headers or response codes. This adapter does not automatically consume those additions or send a price-lock header. Recheck [current API documentation](https://socialmediascraper.org/docs/), [operations](https://socialmediascraper.org/apis/), [OpenAPI](https://socialmediascraper.org/openapi.json) and [pricing](https://socialmediascraper.org/pricing) before paid execution. Free installation and offline preview do not include free API data.

The package version is 0.1.1; unchanged MCP runtime metadata still reports server version 0.1.0. That known difference is retained to avoid changing previously verified runtime code in this packaging revision. `PROVENANCE.json` records the original dated preparation observation; its then-unpublished repository/package fields are historical, not the current distribution status.
