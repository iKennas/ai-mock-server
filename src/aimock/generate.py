import hashlib
import uuid


def _seed(*parts):
    raw = "|".join(str(p) for p in parts)
    return int(hashlib.sha256(raw.encode()).hexdigest(), 16)


def _pick(seed, choices):
    return choices[seed % len(choices)]


_FIRST = ["Alex", "Jordan", "Sam", "Taylor", "Casey", "Riley"]
_LAST = ["Lee", "Kim", "Nguyen", "Patel", "Brown", "Garcia"]
_WORDS = ["alpha", "bravo", "delta", "echo", "foxtrot", "golf"]


def generate(schema, seed_key="root", spec=None):
    """Deterministic fake JSON from an OpenAPI schema fragment."""
    if not schema:
        return {"message": "mock ok", "seed": seed_key}

    if "$ref" in schema and spec:
        from .spec import _resolve_ref

        schema = _resolve_ref(spec, schema["$ref"])

    seed = _seed(seed_key)

    if "enum" in schema:
        return schema["enum"][seed % len(schema["enum"])]

    typ = schema.get("type")
    fmt = schema.get("format")
    name = seed_key.split(".")[-1].lower()

    if typ == "string" or typ is None:
        if fmt == "email" or "email" in name:
            user = _pick(seed, _FIRST).lower()
            return f"{user}.{_pick(seed + 1, _LAST).lower()}@example.com"
        if fmt == "uuid" or name.endswith("id"):
            return str(uuid.UUID(int=seed % (2**128)))
        if fmt == "date-time":
            return "2025-06-15T12:00:00Z"
        if fmt == "date":
            return "2025-06-15"
        if "name" in name:
            return f"{_pick(seed, _FIRST)} {_pick(seed + 2, _LAST)}"
        return f"{_pick(seed, _WORDS)}-{_pick(seed + 3, _WORDS)}"

    if typ == "integer":
        return (seed % 9000) + 100

    if typ == "number":
        return round(((seed % 10000) / 100.0), 2)

    if typ == "boolean":
        return seed % 2 == 0

    if typ == "array":
        item_schema = schema.get("items", {})
        count = schema.get("minItems", 2)
        count = min(max(count, 1), 4)
        return [
            generate(item_schema, f"{seed_key}[{i}]", spec=spec)
            for i in range(count)
        ]

    if typ == "object" or "properties" in schema:
        props = schema.get("properties", {})
        required = set(schema.get("required", []))
        out = {}
        for key, sub in props.items():
            if key not in required and (seed + ord(key[0])) % 3 == 0:
                continue
            out[key] = generate(sub, f"{seed_key}.{key}", spec=spec)
        return out

    return {"mock": True, "seed": seed_key}
