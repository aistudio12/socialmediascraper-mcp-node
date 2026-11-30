# SocialMediaScraper request preview through VoltAgent

An original, MIT-licensed **MCP client compatibility example**, maintained by the SocialMediaScraper provider with AI assistance. It is not an official VoltAgent integration or a model-powered agent demonstration.

[SocialMediaScraper](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs) · [Pricing](https://socialmediascraper.org/pricing)

## Why start with preview?

Before attaching tools to an agent, check that the client can discover their schemas, read operation-specific inputs, and construct a request plan. This example connects VoltAgent's actual `MCPConfiguration` to the published, immutable SocialMediaScraper preview container. A small allowlist exposes three planning tools; the container itself rejects paid execution.

The container includes a dated 197-operation catalog. It does not fetch fresh social profiles, comments, posts, or search results. Every handle below is synthetic. MIT licensing makes this example and the adapter free to use; executing the underlying social-data API separately requires a provider account, an API key and prepaid usage. No provider credentials are accepted by this example.

## Requirements and run

- Node.js 22, npm, and a running Docker Engine on Linux/amd64.
- Public network access for dependency installation and the initial image pull. Runtime test containers use `--network=none`.
- No VoltOps account, model API key, SocialMediaScraper API key, or paid subscription.

From this repository:

```sh
cd examples/voltagent-preview
npm install --ignore-scripts --no-audit --no-fund
docker pull ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862
npm test
```

Direct versions are pinned in `package.json`. The manual GitHub workflow preserves its resolved dependency lock as a CI artifact; a fresh `npm install` can resolve different compatible transitive dependencies. `private: true` prevents accidental npm publication; this example's GitHub source is public.

## What the test does

`smoke.mjs` uses the genuine VoltAgent SDK, not a stub. It checks raw schemas for the server's four tools: `search_operations`, `inspect_operation`, `preview_request`, and `execute_request`.

The configuration enables `filterOnDiscovery` and `checkOnExecution`; its `can` callback allows only the first three. VoltAgent exposes them with the `preview_` namespace. The example calls these executable wrappers, finds the dated 197-operation catalog, inspects `tiktok_profile`, and previews this synthetic input:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle": "synthetic_handle"},
  "idempotency_key": "voltagent-synthetic-001"
}
```

The plan must report `request_sent: false` and include dated cost metadata. The test also checks unknown operation/parameter errors, withdraws preview authorization after discovery and checks the existing wrapper is denied, then disconnects and verifies the container is removed.

For one diagnostic check only, it accesses the underlying MCP client and calls `execute_request` with synthetic confirmation fields. The fixed preview entrypoint must return an execution-disabled error. **Raw `getClient()` access is not claimed to inherit the configuration allowlist.** Likewise, this example does not use `getToolsets()` as an authorization boundary. Use the filtered `getTools()` result when exposing tools to an agent.

## Import-time model registry refresh

The first Ubuntu check reached the tool assertions but failed its zero-socket-attempt assertion: importing VoltAgent in a non-production environment starts a background models.dev registry refresh. The guard blocked that connection; it was a model-directory metadata attempt, not a model inference or paid social-data call. `npm test` now explicitly sets `NODE_ENV=production` before dynamically importing the SDK. The published 2.11.1 implementation enables its automatic registry refresh only outside production. This example does not patch the SDK or disable its network guard. The initial failed run is retained in the CI history.

## Safety and limitations

The shipped container entrypoint fixes execution to disabled and does not read enabling credentials from the environment. An owner who changes its entrypoint or files changes that scope; this is not an authorization boundary against the owner. The Node socket guard is a test diagnostic, not an OS sandbox. It does not cover Docker daemon traffic, package installation, or image pulling. Those setup operations need network access.

The dated adapter catalog may differ from the current public OpenAPI, including optional headers. Inspect current documentation and pricing before implementing live execution. This planner is not an account-level billing cap. No Agent, LLM run, hosted OAuth, paid social-data request, VoltOps deployment, other CPU architecture, or Docker Desktop GUI is tested here.

## Further reading

- [Four-tool Node adapter source and installation](https://github.com/aistudio12/socialmediascraper-mcp-node)
- [20 task-specific guides, pinned documentation snapshot](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)
- [VoltAgent MCP client documentation](https://voltagent.dev/docs/agents/mcp/)
- [VoltAgent MCP authorization documentation](https://voltagent.dev/docs/agents/mcp/authorization/)

See `LICENSE` for the complete MIT license. Dependency licenses remain with their respective authors.
