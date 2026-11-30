# Native Typer commands for offline SocialMediaScraper request planning

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API documentation](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

This original MIT source example gives developers three native Typer subcommands: catalog search, operation-schema inspection and request preview from an explicit local JSON file. It uses actual MCP stdio sessions, machine-readable JSON output, typed options and exit codes. There is no data-execution command, account-key option, model or shell-completion installation.

## Recorded installation

Actually checked: **Typer 0.29.3, MCP 2.3.0, CPython 3.13.5/macOS arm64 and Node 22.22.3**. Node >=20 is required by the underlying package/SDK declarations; Node 20 itself was not tested. The 35-package SHA-256 wheel lock selects the recorded Python/platform wheels; it is not universal Linux/Windows compatibility. `requirements.in` contains direct pins for separate environment resolution.

Download these seven example files into a dedicated folder. With Python and Node already installed:

```sh
curl --fail --location --proto '=https' --tlsv1.2 \
  https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz \
  --output socialmediascraper-mcp-0.1.1.tgz
echo '98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e  socialmediascraper-mcp-0.1.1.tgz' | shasum -a 256 -c -
MCP_PREFIX="$PWD/.node-planner"
mkdir -p "$MCP_PREFIX"
: > .npm-user-empty
: > .npm-global-empty
env -u NPM_TOKEN -u NODE_AUTH_TOKEN npm install --prefix "$MCP_PREFIX" \
  --userconfig "$PWD/.npm-user-empty" --globalconfig "$PWD/.npm-global-empty" \
  --registry https://registry.npmjs.org/ --ignore-scripts --no-audit --no-fund \
  "$PWD/socialmediascraper-mcp-0.1.1.tgz"
MCP_ENTRY="$(node --input-type=module -e 'import {createRequire} from "node:module";import path from "node:path";const r=createRequire(path.join(process.argv[1],"package.json"));console.log(path.join(path.dirname(r.resolve("socialmediascraper-mcp")),"cli.js"));' "$MCP_PREFIX")"
test "$MCP_ENTRY" = "$MCP_PREFIX/node_modules/socialmediascraper-mcp/src/cli.js"
python3 -m venv .venv
.venv/bin/python -c 'import sys; assert sys.prefix != sys.base_prefix'
PIP_CONFIG_FILE=/dev/null .venv/bin/python -m pip install \
  --index-url https://pypi.org/simple --only-binary=:all: --require-hashes \
  --no-cache-dir --no-compile -r requirements.lock
.venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python verify_typer.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY" --guard "$PWD/deny_network.mjs"
```

The Node archive is the existing **GitHub development release v0.1.1**, not npm registry publication. Package metadata says 0.1.1 while unchanged server runtime metadata says 0.1.0. These new example files live in source separately from that immutable archive.

The recorded experiment created a fresh private Python environment, reused all 35 previously cached official wheels after checking every SHA-256, downloaded no new dependencies, and passed `pip check`. Task footprint was about 43.5 MB. It reused the existing isolated Node installation after verifying all 13 package files against the public archive's exact SHA-256-checked contents; it does not claim fresh Node dependency installation in this experiment. Setup downloads in a fresh user environment are separate from runtime counts.

## Commands and inputs

Keep trusted local executable paths explicit. Global options precede the subcommand:

```sh
.venv/bin/python planner_cli.py --help
.venv/bin/python planner_cli.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs" catalog --limit 1
.venv/bin/python planner_cli.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs" inspect tiktok_profile
.venv/bin/python planner_cli.py --node "$(command -v node)" --cli "$MCP_ENTRY" \
  --guard "$PWD/deny_network.mjs" preview tiktok_profile \
  --parameters-file "$PWD/synthetic-parameters.json"
```

`synthetic-parameters.json` contains `{"handle":"example_creator"}`. This is a synthetic fixture; no profile is fetched. Inspect an operation first, then supply its actual documented fields rather than guessing. The file must contain a JSON object up to 64 KiB; malformed JSON, nonfinite constants and a non-object root are rejected locally. Never put secrets in the file, options, URLs, source or terminal history.

Catalog returns the historical total 197 with bounded local results. Inspect exposes the actual `handle` schema. Preview returns MCP data with `request_sent:false`; all successful planning JSON includes `provider_data_request_sent:false`. The raw MCP adapter separately has an execution tool, but this CLI never selects it.

## Actual verification

The source follows the official Typer Skill shipped with 0.29.3: explicit `Typer()` app, `Annotated` arguments/options, native `typer.testing.CliRunner`, and `typer.BadParameter` / `typer.Exit`. No third-party Click extension or global CLI configuration is used.

The recorded genuine run checked:

| Case | Result |
| --- | --- |
| Native generated `--help` | Exit 0, three commands and official website address; no MCP session |
| CliRunner catalog / inspect / synthetic preview | Exit 0, total 197 / actual schema / `request_sent:false` |
| Unknown operation | Actual MCP error JSON on stdout, exit 2 |
| Native `--limit 26` | Exit 2 before another MCP session |
| Unregistered `execute_request` command | Exit 2 before another MCP session |
| Malformed local JSON with a synthetic secret marker | Exit 2 without echoing the marker or opening another MCP session |
| Standard Python CLI subprocess running catalog | Exit 0 and total 197 through the actual `__main__` entry point |

CliRunner opened and closed four genuine stdio sessions. The additional actual subprocess used one more; its successful output occurs only after its session contexts exit. All five Node processes exited with network-guard count zero. Both the parent Python verifier and the separate child Python startup guard observed zero socket attempts. No MCP response was mocked. No execution tool, model, provider or paid data call ran.

The subprocess Python guard was created only inside a temporary test directory and supplied through that child's environment; it was never installed globally. The native app uses a generic exit 1 error for other local adapter failures, but every possible failure type, crash and interrupted call was not tested. Shell completion, interactive prompts, terminal colors, other operating systems and other versions were not tested.

## Fees, authentication and limits

Every independently launched MCP server receives execution `false`, process budget `0` and an empty API key. Fixed command-to-tool mappings allow only search, inspection and preview. These selections are not authorization for the raw execution tool. Optional network guards are verification aids, not a general sandbox.

The bundled 197-operation `2026-11-23.2` catalog is a historical snapshot, not a current price, availability or data-quality guarantee. Installing MIT code and planning locally is free. Real SocialMediaScraper data requires **the customer's own key, prepaid credits and current per-operation fees** through a separate approved execution path. Snapshot process budgets are not provider-enforced or account-wide caps. Recheck official [API docs](https://socialmediascraper.org/docs/) and [pricing](https://socialmediascraper.org/pricing/) before live calls.

Hosted OAuth, live data delivery, model-selected tools and production authentication were not exercised. This is an independent runnable Typer source example, not a separately published Typer/PyPI plugin or framework endorsement. Prepared with AI assistance for the authorized publisher; existing runtime, catalog, licenses, tags and development archive are unchanged.
