# SocialMediaScraper: provider-maintained Scoop bucket

This MIT-licensed third-party bucket packages the existing Node MCP [**v0.1.1 development archive**](https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz). It is not a Scoop Main/known-buckets submission, official endorsement, new npm publication, or hosted social-data service. Maintainer: SocialMediaScraper. The documentation and test were prepared with AI assistance. The following public runs verify the stated Windows scope; GUI clients and other architectures remain untested.

[SocialMediaScraper website](https://socialmediascraper.org/) · [Current API documentation](https://socialmediascraper.org/docs) · [20 scenario guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)

## Installation

Use an existing normal, non-administrator Scoop installation on Windows; follow Scoop's official setup instructions if needed. Then:

```powershell
scoop bucket add socialmediascraper https://github.com/aistudio12/socialmediascraper-mcp-node.git
scoop install socialmediascraper/socialmediascraper-mcp
Get-Command socialmediascraper-mcp
```

The manifest declares Scoop's `main/nodejs` dependency and installs npm dependencies locally inside the app directory using `npm ci --omit=dev --ignore-scripts`. It verifies both the immutable release archive and a separate immutable shrinkwrap by SHA256. It does not modify npm's global prefix, enable lifecycle scripts, create an account, request a provider key, or run an API query during installation. Homebrew and Scoop share the same source archive and dependency lock; their platform-specific launchers and installer tests are separate.

## Connect a client

The command is an MCP stdio server. It waits for protocol input; it does not print an ordinary `--help` screen. Use an MCP client which supports launching Windows command shims. For clients requiring an explicit command interpreter, use the path returned by `Get-Command socialmediascraper-mcp` in the following schematic configuration, preserving Windows JSON escaping:

```json
{
  "mcpServers": {
    "socialmediascraper": {
      "command": "cmd.exe",
      "args": ["/d", "/s", "/c", "\"C:\\replace-with-your-scoop-path\\shims\\socialmediascraper-mcp.cmd\""],
      "env": {
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0"
      }
    }
  }
}
```

This is a configuration shape, not a claim every GUI client handles Windows quoting identically. No GUI installation is tested by the workflow. Its real test uses a literal command path, Windows `cmd.exe /d /s /c`, redirected stdin/stdout, and actual JSON-RPC messages; it rejects shell-control characters in the executable path.

Discover with `search_operations` (`{"query":"profile","limit":5}`), inspect with `inspect_operation` (`{"operation_id":"tiktok_profile"}`), and send these **synthetic** arguments to `preview_request`:

```json
{
  "operation_id": "tiktok_profile",
  "parameters": {"handle":"synthetic_example"},
  "idempotency_key":"scoop-synthetic-example"
}
```

The result is a planned URL/body, idempotency key, dated price estimate and `request_sent:false`, not captured social-data output. Unexpected fields and unknown operations return errors. Inspect each operation's schema before adding pagination or other arguments.

## Free software and paid data

The MIT adapter, catalog lookup, schema inspection and request planning are free software and need no provider key. Real provider social-data execution requires a separate account, API key, payment and current provider terms. `execute_request` exists in the normal adapter and is disabled by default. A deliberate operator opt-in, positive process budget, and per-request confirmation can enable it; this bucket does not permanently remove that capability. The example and test explicitly disable execution and contain no credentials. Local estimates/process budgets are not account-level spending caps. An ambiguous real API failure can still be billable; do not automatically retry it.

The package/archive version is 0.1.1; its unchanged MCP `serverInfo.version` metadata reports 0.1.0. The bundled catalog contains 197 operations from a dated snapshot. Current website schemas/prices may differ, including optional headers even when the count/version label is unchanged. The installer is not a 197-operation typed SDK or a universal schema converter. No model call, live paid-data call, hosted OAuth, GUI client or untested architecture is implied.

## Verification and removal

The manual `Scoop MCP installer` workflow uses a standard public Windows runner, a pinned official Scoop bootstrap/runtime/Main bucket, the exact source commit of this bucket, and a real `scoop install`. It checks installed dependency versions against the shrinkwrap and runs the functional stdio test. The test checks initialization, four tools, dated catalog/schema, synthetic previews including three concurrent requests, errors, disabled execution and clean shutdown. This shares test cases with the macOS installer; it is a separate platform run, not additional unique use cases. It is not a production network sandbox or a guarantee for every operator configuration.

Actual public Windows-2025 verification on 2026-12-01:

- [Initial installation run](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46605160711): checksummed archive and shrinkwrap downloaded, eight production dependency versions matched, actual installed Windows command shim passed 18 MCP checks using the runner's Node 22.23.5. Scoop's Node 26.13.1 was installed, but GitHub's next step had selected Node 22; this difference was observed rather than reported as a Node 26 result.
- [Scoop-managed Node run](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46606221749), tested source `2a9bd3d868297873fa5a7f88101564947c6592aa`: workflow persists the managed Node PATH between steps and asserts the real executable path. The actual outputs were `SCOOP_RUNTIME_PATH_OK node=v26.13.1` and `SCOOP_MCP_PREVIEW_OK checks=18 node=26.13.1 providerKeys=0 paidCalls=0`. Installation, dependency-lock verification, functional checks and app/bucket removal all passed. The runtime, manifest, test and original release archive were unchanged; the workflow PATH handling was corrected.

These are 18 shared test cases executed on two observed Node versions, not 36 distinct use cases. Bootstrap, runtime and Main bucket commits are fixed in the workflow; future upstream updates need their own verification.


```powershell
scoop uninstall socialmediascraper-mcp
scoop bucket rm socialmediascraper
```

This removes the app and this bucket, without automatically removing a shared Node dependency. Dependencies retain their respective licenses. Installer/test/docs use the repository MIT license.
