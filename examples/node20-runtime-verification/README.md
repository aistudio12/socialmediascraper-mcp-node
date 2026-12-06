# Node 20.19.6: real stdio check, no paid data

This is an additional **dated runtime-compatibility check**, not another MCP server, a new release or a desktop-client certification. [SocialMediaScraper](https://socialmediascraper.org/) provides the separate prepaid data API. Read its [documentation](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before enabling retrieval.

## What was actually run

On 2026-12-06, Node **20.19.6**, macOS arm64, official modular MCP SDK **2.4.0**. The same Node executable ran this real SDK client and the installed CLI child. Four tools were discovered. Four tool calls checked a 197-operation catalog, input inspection, a synthetic unsent `tiktok_profile` preview and refusal of `execute_request` under the default-off/zero-budget environment. No model was configured. No provider or paid-data request ran. The child diagnostic network guard recorded zero attempts.

The installed artifact was the existing GitHub development prerelease **0.1.1**, SHA-256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. All 13 installed adapter files matched that verified archive before and after the check. Existing dependencies were reused; there was no SDK/runtime download or clean dependency installation for this check. The unchanged MCP initialize metadata still reports **0.1.0**. The original 24 source tests remain their earlier evidence; they were not rerun or added to this call count.

## Reproduce with an installation you own

Use an actual Node 20 executable. No change to a global MCP configuration is needed. `node --version` must name the version you intend to test. These commands assume you downloaded the three example files (`verify.mjs`, `deny-ip-network.mjs`, this guide) together, separately from the immutable development archive:

```sh
# Setup uses network and may download dependencies; it does not retrieve API data.
npm install --ignore-scripts --no-audit --no-fund --prefix ./mcp-test \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz \
  @modelcontextprotocol/client@2.4.0

# Replace node with the actual Node 20 executable if another version is on PATH.
node --version
node ./verify.mjs ./mcp-test ./node20-verification-output
```

The verifier imports the separate official modular client SDK, so install `@modelcontextprotocol/client@2.4.0` explicitly as shown above. Installing only the server archive does not provide that client dependency.

Verify the archive digest before installing when establishing artifact identity. A GitHub versioned asset URL alone can be replaced; it is not a cryptographic pin. This package has not been published by package name to npm or PyPI. The example starts `src/cli.js` from the specified local prefix, with an empty key, `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. It does not invoke npm during MCP startup. Output files go only to the explicit test-output directory.

## Additional Ubuntu Linux x64 verification

The [2026-12-06 consumer CI run](https://github.com/shisan12323/socialmediascraper-node20-docs-contribution/actions/runs/47641219981) passed with **Node 20.19.6**, modular client SDK **2.4.0**, on Linux x64 using the standard GitHub-hosted `ubuntu-latest` runner. [Recorded Linux evidence](verification-linux.json) is separate from the original macOS `verification.json`.

This run first verified the public 0.1.1 archive digest, installed it and the **separate client SDK** into a previously absent isolated npm prefix with lifecycle scripts disabled, and matched all 13 adapter files to the archive. Setup downloads packages; the subsequent guarded runtime uses only local stdio. It discovered the four tools and made four additional calls: dated catalog search, parameter inspection, a synthetic unsent preview, and default-disabled execution refusal. Both parent and child diagnostic guards recorded zero network attempts; model, provider and paid-data calls were zero. This does not claim a completely empty runner image/cache, a desktop-host test, or a new package-registry publication.

The tested harness checkout was `a775a169bc0a8d43891240ca93384261d317b36a`; the manual consumer workflow revision was `a6eebbede9beb4bf94e3115ac544b84b3986f3b9` on the contributor's public fork. Later evidence/docs commits leave the tested harness and adapter unchanged. The workflow uses only `contents: read`, no supplied secrets, and manual dispatch. It is not proposed for the upstream repository. An initial workflow syntax validation failed because `runner.temp` was placed in job-level environment settings; that rejection is preserved in the run history. After moving those paths to the setup step, the actual dispatched verification passed.

## Interpret the result narrowly

`verification.json` is the recorded run of this portable harness, not a current-price or availability assertion. The bundled spec (`2026-11-23.2`) and prices (`2026-11-23.retail-1`) are historical. A later schema may keep its label while changing optional headers or response codes. The synthetic handle is not retrieved user data. Search/inspect/preview are local; real retrieval needs a customer's prepaid key, opt-in, positive estimated budget and per-request confirmation/version inputs. An estimate is not a billing cap or credit reservation; failures can be billed, and a boolean is not proof of human approval.

The guard is a diagnostic JavaScript preload over known network entry points, **not an OS security sandbox or a security audit**. Do not use it as an isolation boundary for untrusted code. The dated macOS and Linux runs do not establish other Node 20 patches, Windows, desktop MCP hosts, hosted OAuth or paid API execution. This documentation and harness are AI-assisted; the runtime/catalog/licence/tag/release bytes are unchanged.
