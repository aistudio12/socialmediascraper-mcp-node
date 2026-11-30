# Offline tests

Run `npm ci --ignore-scripts` and `npm test` from the repository root. The reviewed preparation passed 24 Node tests on Node22.22.3, including a genuine SDK stdio session and mocked HTTPS execution. The test-only mock is excluded from the package file allowlist. These tests do not query live paid APIs or certify desktop MCP-host compatibility.
