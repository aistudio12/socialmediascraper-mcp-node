# Client installation: recorded environments and lock-file scope

[Official website: socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

The Python examples were actually checked with **CPython 3.13.5 on macOS arm64**. Their fully hashed wheel locks select compatible archives for that recorded environment. These are reproducibility records, **not universal Linux/Windows or all-Python-version locks**. Other platforms were not directly tested.

A different platform can require a different wheel hash, a marker-dependent dependency or another compatible dependency resolution. A hash rejection is not evidence that the data service failed. Do not discard integrity checks merely to hide the mismatch. Use the guide's stated direct versions to resolve and generate an environment-specific dependency/hash lock, then rerun its verification. That other-platform resolution/runtime is outside the recorded tests. The [FastAPI example](examples/fastapi-planner/requirements.in) includes an explicit direct-version input file.

Use separate environments: the mcp-use, Strands and mcp-agent examples pin MCP 1.30.0; the FastMCP and Agent Framework examples pin MCP 2.3.0. Installed package major versions and the negotiated MCP wire protocol are separate concepts. Do not merge their locks into one environment.

Always create a fresh virtual environment and invoke its lexical interpreter path:

```sh
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix; print(sys.prefix)'
```

Resolving the interpreter symlink before invoking pip can select system Python instead. The examples do not require editing global MCP configuration, global npm/pip configuration or a user's secret store.

The .NET examples target net10.0 and were run with .NET SDK 10.0.103. Their NuGet lock content hashes are distinct from ZIP archive SHA-256/SHA-512 digests; locked restore validates the NuGet lock, while the recorded archive digests identify the downloaded archives. Other runtimes/operating systems were not run here.

The Node adapter declares Node >=20; the client experiments used Node 22.22.3. Node 20 itself was not directly tested. Install the existing explicit GitHub development archive from the main README, not an assumed npm-registry package. Its SHA-256 remains `98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e`. Metadata 0.1.1 and unchanged MCP runtime 0.1.0 are separate, and the later source examples are not inside that immutable archive.

The client runs configured no model and made no provider-data or paid requests. The local FastAPI HTTP verification intentionally uses loopback connections; it does not claim zero networking. Desktop approval flows, model selection, hosted six-tool OAuth and live provider delivery are outside these examples.

Free code installation/discovery/schema/preview does not include free API data. Actual provider requests require the customer's account/key, prepaid balance and current per-operation charges. The bundled 197-operation `2026-11-23.2` snapshot is historical metadata, not a live price, availability guarantee or provider-enforced spending cap.
