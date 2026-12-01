# SocialMediaScraper: provider-maintained Homebrew tap

This is a provider-maintained, MIT-licensed installer for the existing Node MCP development archive v0.1.1. It is a third-party tap, not a Homebrew/core submission, endorsement, bottle, or npm registry publication. Maintainer: SocialMediaScraper. This guide and test were prepared with AI assistance and reviewed against the actual source. See the public workflow result for installation verification status.

[SocialMediaScraper website](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs) · [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)

## Install

Install Homebrew first using its official instructions. Then use this exact explicit repository URL: this repository does not use Homebrew's conventional `homebrew-` name.

```sh
brew tap aistudio12/socialmediascraper https://github.com/aistudio12/socialmediascraper-mcp-node.git
brew install aistudio12/socialmediascraper/socialmediascraper-mcp
brew test aistudio12/socialmediascraper/socialmediascraper-mcp
```

Homebrew installs its current Node dependency and installs application dependencies under the formula's `libexec`, without modifying npm's global user prefix. The formula pins the 35,283-byte public development archive by SHA256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; the separately checksummed `npm-shrinkwrap.json` pins the complete dependency graph. The formula makes one packaging-only overlay to the extracted `package.json`: it adds `npm-shrinkwrap.json` to the existing `files` allowlist before Homebrew repacks it. This does not change server/planner/executor/catalog code or the original release archive. Lifecycle scripts remain disabled. Install needs network access for Homebrew, the release archive, and the pinned npm dependencies; runtime catalog and preview tools operate locally.

## Connect an MCP client

Run `command -v socialmediascraper-mcp` and put the returned absolute path in your client's stdio configuration. Example configuration (replace the path with your result):

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "/absolute/path/from-command-v/socialmediascraper-mcp",
      "env": {
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0"
      }
    }
  }
}
```

This command is an MCP stdio server: it waits for protocol input rather than printing a CLI help screen. No API key is needed for `search_operations`, `inspect_operation`, or `preview_request`. Start with `search_operations` using `{"query":"profile","limit":5}`, then `inspect_operation` using `{"operation_id":"tiktok_profile"}`.

Synthetic preview arguments, not a real person's profile or a captured provider response:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle":"synthetic_example"},
  "idempotency_key":"brew-synthetic-example"
}
```

`preview_request` returns a planned URL, idempotency key, dated estimated unit/total USD cost and `request_sent:false`. It does not fetch social data. Unknown operation IDs and unexpected operation-specific fields return errors. See the operation schema before adding pagination or other arguments; the adapter is not a universal schema-converting SDK.

## Fees, execution, and scope

The MIT adapter and planner are free software; the provider's social-data backend requires a separate account, API key, and payment under its current terms. The normal adapter includes `execute_request`, disabled by default. An operator can deliberately enable it with the documented environment, positive process budget and explicit per-request price/version confirmation. This Homebrew installer does not permanently disable that opt-in capability. The example configuration and test explicitly keep it disabled and contain no real credentials. Local estimates/process budgets are not an account-level spending cap. Errors can be billable on a real provider request: never automatically retry an ambiguous paid failure.

The package/archive version is 0.1.1; its unchanged MCP `serverInfo.version` metadata currently reports 0.1.0. The archive contains a dated 197-operation catalog, not a live price/availability guarantee. A later website OpenAPI snapshot may add optional headers or other semantics without changing the operation count/version label. Check current provider documentation before enabling paid execution. No GUI-client install, model call, hosted OAuth, live paid data call, Linux Homebrew, or other architecture is claimed by the macOS workflow.

## Verify and remove

The manual `Homebrew MCP installer` GitHub workflow taps this repository, checks out its exact tested source commit, performs a real `brew install`, verifies installed dependency versions against the immutable shrinkwrap, and runs the same functional `brew test` against the installed executable. The test performs actual JSON-RPC initialization, lists four tools, reads the dated catalog/schema, validates synthetic previews including three concurrent requests, checks errors/disabled execution, and closes stdio cleanly. It does not replace the server/SDK with mocks. `providerKeys=0 paidCalls=0` describes this test, not all possible operator configurations. It is not a production network sandbox.

```sh
brew uninstall aistudio12/socialmediascraper/socialmediascraper-mcp
brew untap aistudio12/socialmediascraper
```

Dependencies have their own licenses retained in installed package directories. The formula, example, test, and documentation use the repository's MIT license.

## Verified installation scope

The [completed macOS CI run](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46610680174) tested source `f7e8c75ffe9bb02e12b2d0a8ab887640cf67541c` on the standard `macos-15-intel` runner. The actual install, eight production dependency versions against shrinkwrap, 18 installed stdio assertions, Homebrew Ruby style, and `brew audit --strict` all passed on 2026-12-01. This establishes Intel macOS installation for that source, not Apple Silicon, Linux, a GUI client, live paid execution, or hosted OAuth.

Earlier failures are preserved in the workflow history: missing packaged shrinkwrap, unavailable ARM runner, metadata overwrite handling, two style offenses, and a redundant version declaration. The final runner still reported checkout Node deprecation, preinstalled AWS SAM tap deprecations, and an unrelated preinstalled Hashicorp Vagrant import annotation; these did not fail the completed job. No zero-warning claim is made.
