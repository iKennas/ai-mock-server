# ai-mock-server

Point at an OpenAPI 3 spec, get a working mock API with realistic-ish sample
data. Responses are **deterministic** — same route always returns the same
shape and values, which makes frontend work and contract tests less flaky.
Optional `--polish` runs payloads through an LLM stub when you want prettier
strings (offline by default).

Handy when the real backend isn't ready yet but the mobile team already has
the swagger file.

## Install

```bash
pip install -e ".[dev]"
```

## Use

```bash
aimock serve openapi.yaml --port 8000
```

Then hit the routes from the spec:

```bash
curl http://127.0.0.1:8000/pets
curl http://127.0.0.1:8000/__aimock/routes   # list what was registered
```

Add `--polish` to run responses through an OpenAI-compatible endpoint (or the
offline stub when no key is set).

## Generator

Schema types map to seeded fakes:

| type | example |
|------|---------|
| `string` + `format: email` | `alex.lee@example.com` |
| `string` + name contains `id` | stable uuid |
| `integer` | 100–9099 from seed |
| `array` | 1–4 items, recursively filled |
| `object` | walks `properties`, respects `required` |

Same seed key → same JSON every time.

## Tests

```bash
pytest -q
```

## License

MIT
