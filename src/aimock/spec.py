import json
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Operation:
    method: str
    path: str
    operation_id: str
    summary: str
    status: int
    schema: dict | None


def load_spec(path):
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith((".yaml", ".yml")):
        return yaml.safe_load(text)
    return json.loads(text)


def _resolve_ref(spec, ref):
    if not ref.startswith("#/"):
        return {}
    parts = ref.lstrip("#/").split("/")
    node = spec
    for part in parts:
        node = node[part]
    return node


def _pick_schema(spec, responses):
    for code in ("200", "201", "default"):
        if code not in responses:
            continue
        content = responses[code].get("content", {})
        for mime in ("application/json", "text/json"):
            if mime in content:
                schema = content[mime].get("schema", {})
                if "$ref" in schema:
                    return _resolve_ref(spec, schema["$ref"])
                return schema
    return None


def list_operations(spec):
    ops = []
    paths = spec.get("paths", {})
    for path, methods in paths.items():
        for method, detail in methods.items():
            if method.startswith("x-"):
                continue
            m = method.lower()
            if m not in {"get", "post", "put", "patch", "delete", "head", "options"}:
                continue
            responses = detail.get("responses", {})
            status = 200
            if "201" in responses:
                status = 201
            schema = _pick_schema(spec, responses)
            ops.append(
                Operation(
                    method=m,
                    path=path,
                    operation_id=detail.get("operationId", f"{m}_{path}"),
                    summary=detail.get("summary", ""),
                    status=status,
                    schema=schema,
                )
            )
    return ops
