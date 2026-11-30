# Source and registry publication status

This repository contains the native Node.js client source. It is not an npm registry publication. The package name is proposed; a prior registry 404 did not reserve it. No working registry-based npx installation is claimed.

The runtime is native JavaScript using the official MCP SDK server v2.4.0. The Python repository supplies the pinned public API catalog and provenance, not a runtime wrapper.

Preparation checks passed 24 Node tests and separate installed-tarball SDK stdio checks. Tests used offline calls and mocked HTTPS, with zero real paid data calls. Node22.22.3 was tested; the declared Node20 minimum and desktop MCP hosts were not tested.

Registry publication still requires the correct authorized npm account and current name ownership, final package metadata/contents, current dependency review and the registry's normal authentication/2FA requirements. No account or token has been used to publish this package.

The MIT client is free; real SocialMediaScraper data requests require a separate commercial account, key and prepaid credits. Execution is disabled by default. The process-local snapshot budget is not a server billing cap.

Official references:
https://ts.sdk.modelcontextprotocol.io/v2/serving/stdio
https://ts.sdk.modelcontextprotocol.io/v2/servers/tools.html
https://docs.npmjs.com/creating-and-publishing-unscoped-public-packages/
