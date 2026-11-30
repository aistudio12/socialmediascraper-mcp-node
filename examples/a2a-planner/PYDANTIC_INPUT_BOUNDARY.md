# Pydantic input boundaries in the local request planner

[SocialMediaScraper — socialmediascraper.org](https://socialmediascraper.org/) · [API docs](https://socialmediascraper.org/docs/) · [Current pricing](https://socialmediascraper.org/pricing/)

The actual local service uses a `TypeAdapter` over a union discriminated by `action`. Its three models forbid extra top-level fields and constrain selected strings and integers. This small, original MIT probe imports that actual service's models; it does not duplicate a reduced schema or replace its MCP client with a mock.

## Reproduce the input-only check

Follow [the installation guide](README.md) for the six service/setup files and its exact Node development archive. Also download `verify_input_boundary.py` and this note into that folder. The recorded environment is **Pydantic 2.14.4, CPython 3.13.5/macOS arm64**, from the existing fully hashed 44-package A2A environment. No new dependencies were installed for this probe. The wheel lock is platform-specific; this is not a universal Linux/Windows or Pydantic-version claim.

```sh
.venv/bin/python verify_input_boundary.py \
  --node "$(command -v node)" --cli "$MCP_ENTRY"
```

`MCP_ENTRY` comes from the install guide's prefix-aware resolver. The service constructor verifies that this file exists, but this input-only probe never starts Node or opens an MCP session. Python socket connections are denied and counted as a verification aid; the successful run observed zero attempts. No Agent, LLM, provider or paid data call is involved.

## What was observed

- Search, inspect and preview message shapes select the expected union variant.
- A numeric string `"5"` is converted to integer `5` by the current service's default validation. The same call with `strict=True` rejects it with `int_type`. The base class name `StrictInput` refers to its extra-field policy; the service does **not** configure `strict=True` globally.
- Six invalid inputs are rejected with their actual Pydantic error types: unknown action (`union_tag_invalid`), extra top-level synthetic credential (`extra_forbidden`), search limit 26 (`less_than_equal`), query length 201 (`string_too_long`), missing operation (`missing`) and malformed JSON (`json_invalid`). The probe does not print raw input values from validation errors.
- Four invalid service messages return only `ok:false`, a generic `invalid_input` error and `provider_data_request_sent:false`, without echoing a synthetic credential. They start zero MCP sessions and forward zero tools. One of these exercises the service's separate 8,192-byte message cap; that cap is not supplied by Pydantic and is not a general HTTP ingress guarantee.
- `parameters: dict[str, Any]` deliberately leaves operation-specific nested data untyped at this layer. A nested `unexpected_field` passes this envelope adapter. The separate full A2A/MCP verification in `verify_a2a.py` observed the real downstream MCP rejection. Passing an envelope is not proof that its nested API request is valid.

This is input-only validation, not an authorization system, general security audit or Pydantic AI compatibility test. Raw validation errors can contain supplied input; the service emits a generic response rather than returning those errors directly. Its allowlist chooses planning tools, while independently launched MCP execution remains disabled with budget zero and no key.

The bundled 197-operation snapshot is historical. Free MIT installation and local validation/preview do not include free SocialMediaScraper data. Real execution needs the customer's own key, prepaid credits and current per-operation pricing through a separately approved path. The hosted OAuth MCP, live data delivery, durable Tasks and production authentication were not tested by this probe. Prepared with AI assistance for the authorized publisher; no upstream endorsement is claimed.
