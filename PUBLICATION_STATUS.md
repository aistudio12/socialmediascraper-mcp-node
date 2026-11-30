# Source and registry distribution status

[SocialMediaScraper](https://socialmediascraper.org/) publishes this MIT native Node.js adapter at https://github.com/aistudio12/socialmediascraper-mcp-node .

## Current public source distribution — checked 2026-11-30

The [GitHub v0.1.1 development prerelease](https://github.com/aistudio12/socialmediascraper-mcp-node/releases/tag/v0.1.1) is published with `socialmediascraper-mcp-0.1.1.tgz` (35,283 bytes). Its public asset SHA-256 is `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`; GitHub's current release API digest matches the previously downloaded and installed archive. README.md now includes the exact public download installation command and explicit offline host settings.

This is GitHub source/development distribution, not npm registry publication. The anonymous npm registry package lookup returned 404 at this check; that observation is dated and does not reserve a package name or promise future availability. Install the explicit GitHub archive rather than assuming a package-name `npx` install works.

The original v0.1.0 development release and existing v0.1.1 tag/asset remain separate. Version 0.1.1 changed package metadata and documentation; its runtime code, fixed API catalog and MIT license are byte-identical to the verified source revision `b36d56b5b165f2b9778c2a9d7c52800b77909b81`. The MCP server still advertises runtime 0.1.0. Newer source README/framework example commits do not alter the immutable release asset's bytes or hash.

## Recorded validation and its boundaries

The original runtime preparation passed 24 Node tests and two installed-tarball real SDK stdio checks on Node 22.22.3, with zero real paid requests. Those are historical runtime checks, not a claim that every later documentation change reran the suite. The declared Node >=20 floor and desktop MCP hosts were not directly tested.

The public source also includes separately tested examples for [FastMCP 4.2.6](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/3cf13cf3b3241a4c14ba46e35b100dab764f21f4/examples/fastmcp) and [Haystack 2.23.0 with mcp-haystack 2.2.0](https://github.com/aistudio12/socialmediascraper-mcp-node/tree/8f57d88cec09952565e8a9a67ecf370701f34f0f/examples/haystack). Their real clients discovered all four tools, exercised the three offline tools and verified default-disabled execution; network guards recorded zero provider attempts and no LLM was configured. The Haystack example has an explicitly pinned compatibility scope, not general latest-version support. Neither example is a framework approval, a hosted OAuth test or a live-data test.

Free installation and offline previews do not provide free API data. Real requests require the customer's account/key, prepaid credits and per-operation fees. Execution defaults disabled, budget defaults zero, and local process reservations are not server-enforced or account-wide billing caps. See current [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing).

`PROVENANCE.json` preserves the original dated catalog/preparation observations. Its historical then-unpublished fields and older archive documentation do not override the later verified source-release status. Do not infer a registry approval, desktop-host pass, paid API test or universal security certification from these offline records.
