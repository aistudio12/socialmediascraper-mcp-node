# SocialMediaScraper: offline request planning

[SocialMediaScraper](https://socialmediascraper.org/) provides social-data APIs and an MIT local stdio MCP adapter. This extension configures the existing Node adapter; it is not a new hosted service. [API documentation](https://socialmediascraper.org/docs), [current pricing](https://socialmediascraper.org/pricing), and [MCP documentation](https://socialmediascraper.org/mcp).

## Install and inspect

Prerequisites: an installed Gemini CLI, Git, and Node.js with npm. The package declares Node >=20; its stdio SDK path was tested on Node22.22.3. Node20 and the Gemini conversational host have not been directly tested. The extension installer and model account follow Gemini's own availability and pricing; no free model inference is promised.

```sh
gemini extensions install https://github.com/aistudio12/socialmediascraper-mcp-node --ref main
gemini extensions list
```

Review the manifest and installation consent before accepting. Pin `--ref` to a reviewed source commit for a repeatable extension install. This manifest runs `npm exec` against the exact public GitHub development-release tarball, not an npm-registry package-name release. First launch downloads the package and its dependencies; `--ignore-scripts` disables npm install lifecycle scripts. No customer API credential is required for this offline configuration.

Release asset SHA256: `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Package0.1.1 retains the previously verified runtime's reported serverVersion0.1.0. Source/release details are in this repository's README and PUBLICATION_STATUS. Installing from main includes this extension; the original v0.1.1 tarball does not include these later extension files.

## Use the three exposed planning tools

1. `search_operations` — search the bundled operation catalog. Start with `{"query":"tiktok","limit":5}` and use an operation_id actually returned by the catalog.
2. `inspect_operation` — read the selected operation's exact input schema, method, path and pricing metadata. Example: `{"operation_id":"tiktok_profile"}`.
3. `preview_request` — build a plan without sending a data request. Synthetic example: `{"operation_id":"tiktok_profile","parameters":{"handle":"example"},"idempotency_key":"gemini-offline-preview-001"}`.

Example user request: "Inspect tiktok_profile, then preview a request for the synthetic handle example. Show its URL, required inputs, snapshot price metadata and limitations; do not execute a data request."

The output is a request plan, not a real profile, successful lookup, or retrieved social record. Label all example inputs synthetic. Explain any schema error and ask for the missing input; never invent an API response.

## Execution and cost boundary

The server discovers four tools, but this extension exposes only the three planning tools to the model. `execute_request` is excluded by `includeTools`; its environment also explicitly sets `SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false` and `SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0`. Keep these settings. Do not turn on execution, add credentials, make provider HTTP requests, or quote the preview as current billing approval.

The197-operation catalog is a fixed snapshot labelled2026-11-23.2. Preview estimates are historical, not a live quotation. Real API data calls outside this example require a user's own account/key, current pricing, explicit cost approval and an enabled budget. Free MIT installation does not make data execution free. Never put credentials into this context file, prompts, screenshots or version control.

## Verification and limitations

The Node MCP SDK stdio path has actually discovered four tools, inspected an operation, built a preview and rejected default-disabled execution with zero provider requests. Those checks do not establish Gemini model/tool-selection behavior, client installation success, or hosted OAuth functionality. The documented hosted MCP service exposes a different six-tool surface; no hosted authentication or paid endpoint was exercised here. On command-not-found, check Node/npm PATH; on download failure, report the setup error rather than claiming provider downtime. On input failure, follow the exact inspect_operation schema.

This extension's files and canonical adapter retain MIT licensing. The gallery is a separate automatic indexing service; a public manifest/topic is not proof that the gallery has listed it.
