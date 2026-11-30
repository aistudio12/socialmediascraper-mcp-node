# SocialMediaScraper MCP request preview from Bun

An original MIT consumer example maintained by the SocialMediaScraper provider with AI assistance. The question is specific: can Bun 1.4.5 run the genuine MCP client package's stdio transport, retain matching replies for concurrent previews, close its child process cleanly, and do the same after compiling the consumer into an executable?

[SocialMediaScraper website](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs) · [Pricing](https://socialmediascraper.org/pricing)

## Install and run

Requires Bun 1.4.5 and a running Linux/amd64 Docker Engine. Dependency installation and the first public image pull need network access. No SocialMediaScraper/model key, provider account, agent host, or paid plan is required.

```sh
cd examples/bun-preview
bun install --ignore-scripts
docker pull ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862
bun smoke.ts
bun build smoke.ts --compile --outfile sms-bun-preview
./sms-bun-preview
```

The direct MCP client dependency is pinned to `@modelcontextprotocol/client` 2.4.0. The manual workflow preserves its resolved Bun lock as a 14-day artifact; without that lock, compatible transitive versions can vary on a fresh install. The SocialMediaScraper adapter itself is supplied by the immutable public image, not by an assumed npm registry publication. `private: true` prevents accidental publication of this consumer package; this source is public.

## What is exercised

`smoke.ts` uses the real MCP `Client` and `StdioClientTransport` packages under Bun. Those library internals use Node-compatible facilities; cleanup observation uses Bun's native `Bun.spawnSync`. The container runs with no external network, a read-only filesystem, dropped Linux capabilities, and fixed disabled paid execution.

The script discovers `search_operations`, `inspect_operation`, `preview_request`, and `execute_request`; checks the dated 197-operation catalog; inspects the `tiktok_profile` input schema; and previews a synthetic handle. The plan must keep `request_sent: false`, its synthetic handle and idempotency key, and dated cost metadata.

Unknown operations and unexpected operation parameters must return tool errors. A diagnostic execution call with synthetic confirmation fields must still be refused. Finally, three previews run concurrently on the same MCP connection, and every reply must retain its matching handle/idempotency key. Closing the client must remove the named stdio container.

No source-code changes to Bun, the MCP SDK, or the adapter are needed by this example. This is release-runtime consumer testing, not an upstream Bun regression test or a claim of complete Node compatibility.

## Interpreted versus compiled

The manual public-Ubuntu workflow executes the TypeScript source under Bun, compiles the same source with `bun build --compile`, and runs that executable separately. Both test processes use `sudo unshare --net` and check the actual IPv4/IPv6 route tables are empty. This isolation applies to the client test processes; package installation, compiler setup, and image pulling happen earlier with network access. It is not a connection-attempt counter or a production sandbox.

Normal commands above do not request a network namespace; `--isolated` is reserved for the workflow's already isolated process and must not be used to pretend an ordinary networked process is isolated. The Docker Engine is reached through its local Unix socket. The compiled consumer still requires that local Docker Engine and the fixed image; it is not a standalone server or a bundle containing the container image.

## Boundaries and costs

The catalog is a dated 197-operation planning snapshot, not live social data. The example tests only the selected profile preview operation and diagnostic errors. All handles are synthetic. The original MIT client/example are free; actual API data execution in a separately enabled client requires a provider account, API key, and prepaid usage. A local process budget does not cap account-wide billing. Current schema/optional headers and prices can differ from the dated image.

No Agent or LLM call, paid data request, hosted OAuth, cloud deployment, Docker Desktop GUI, other architecture, benchmark, or broad Node/Bun compatibility suite is tested. Changing the fixed container entrypoint changes its preview-only scope; it is not protection against an owner who controls commands/filesystem.

## Further reading

- [Node MCP adapter source and installation](https://github.com/aistudio12/socialmediascraper-mcp-node)
- [20 task-specific guides, pinned documentation snapshot](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md)
- [Bun Node.js compatibility documentation](https://bun.com/docs/runtime/nodejs-compat)
- [Bun's official GitHub Actions setup guide](https://bun.com/guides/runtime/cicd)

Full MIT license in `LICENSE`; dependency licenses are unchanged.
