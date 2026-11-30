# Preview-only SocialMediaScraper MCP container

Maintainer: SocialMediaScraper. Original AI-assisted MIT wrapper. [Website](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs) · [Current OpenAPI](https://socialmediascraper.org/openapi.json).

This image packages the actual Node v0.1.1 development-release adapter, verified with SHA-256 `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. It is a **local stdio server with a fixed preview-only entrypoint**, not a hosted MCP endpoint, a new npm-registry publication, or Docker MCP Catalog approval.

The bundled dated catalog has 197 operations. The four Node tools are `search_operations`, `inspect_operation`, `preview_request`, and `execute_request`. With the shipped entrypoint, `execute_request` is disabled by its explicit configuration. Setting paid-execution environment variables will not enable it. The underlying adapter code retains opt-in execution capabilities. Overriding or modifying this entrypoint is outside this preview configuration; the container is not an authorization boundary against someone who controls its command or filesystem.

## Verified public installation

The public GHCR tag is `v0.1.1-preview1`; no `latest` tag is claimed. Prefer this exact runtime digest:

```sh
docker run --rm -i --network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862
```

[Build and publish](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46527172024/job/142231164555) passed, followed by [a separate anonymous pull and 11 actual MCP SDK checks](https://github.com/aistudio12/socialmediascraper-mcp-node/actions/runs/46527539193/job/142232483075). The latter used a fresh empty Docker credentials directory and then tested two containers with external networking disabled. The actual image platform was `linux/amd64`, running as `node`; other architectures and desktop MCP client GUIs are untested. It was built from revision `50c4519791139ce8a1388d0ba5118aa3e3ec427b`; later source documentation does not change that immutable image.

The package page also retains an old untagged provenance attachment beginning `9d08...`. That `unknown/unknown` in-toto document is **not runnable**; do not use its digest. The runtime digest above has ten actual filesystem layers and the fixed `/app/entrypoint.mjs` entrypoint.

## Build and run

A compatible OCI/container runtime is required. From the repository root:

```sh
docker buildx build --load --provenance=false --sbom=false -t socialmediascraper-preview examples/container
docker run --rm -i --network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges socialmediascraper-preview
```

The stdio process expects MCP JSON-RPC from a compatible client, not ordinary CLI arguments. It reserves stdout for that protocol. Example client configuration after building:

```json
{
  "mcpServers": {
    "socialmediascraper-preview": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges", "socialmediascraper-preview"]
    }
  }
}
```

No provider account, API key or model key is needed for these local tools. Do not add `-t` for a terminal or mount credentials into the image. No files or volumes are required. A valid synthetic preview uses `operation_id=tiktok_profile`, `parameters={"handle":"synthetic_handle"}` and `idempotency_key=container-synthetic-001`. The result's `request_sent=false` identifies metadata, not fetched user data.

## Validation boundary

The manual workflow first builds and tests without publishing. `smoke.mjs` uses the actual MCP client SDK over `docker run` stdio. It checks the exact four-tool surface, 197 catalog entries, input inspection, a synthetic preview, invalid input/unknown operation errors and blocked execution. A second container receives synthetic execution environment settings to check that the fixed entrypoint still refuses execution. Both test containers have external networking disabled. There is no model or host-client GUI test.

Builds require the public Node base image, the hash-verified GitHub release and npm dependencies. Those setup downloads are separate from offline invocation. The cloud workflow configures Google's documented public-image cache through the Docker daemon; no registry account, personal access token or cloud trial is created. The initial ECR-base build passed, but the next ECR pull returned 429, so that failed run never pushed an image. The changed base source must pass the complete checks again. The base tag and transitive dependency resolution can change across builds; use the published content digest once available, and consult the workflow's resolved dependency tree and runtime platform. No reproducible-build, security certification or vulnerability-free claim is made.

The image and test-only SDK client have separate dependency trees. The wrapper retains the adapter's MIT license and contains no secret. Tests and source preparation alone do not prove a public registry push or anonymous pull; those states must be verified separately. One interrupted publication exposed only an in-toto provenance attachment with unknown/unknown platform, which is not a runnable image. Do not install that attachment digest. The workflow now requests a single-platform local image with automatic provenance/SBOM attachments disabled, then runs the complete checks before push. No signed-provenance, SBOM or supply-chain certification claim is made.

## Costs and limits

MIT client/wrapper code is free. GHCR public image distribution is a separate service under GitHub's current terms. Your runtime's hosting/storage/network can have its own costs. The shipped preview entrypoint does not execute data requests; actual SocialMediaScraper retrieval outside that configuration requires a separately authorized funded account and may be charged.

This is a dated request/price catalog, not a live quote or account-level spending cap. Compare current OpenAPI before any separately implemented execution; equal version labels do not establish byte-identical metadata. The container does not refresh its catalog, scrape data, retry requests, paginate or top up an account. Supplied search text and identifiers appear in preview output, so use synthetic non-sensitive inputs. The [20 task guides](https://github.com/aistudio12/socialmediascraper-mcp/blob/724ae6103d7f12b5212e3e60ad5399f2b64fd36e/docs/skills/index.md) explain broader research tasks and execution boundaries.
