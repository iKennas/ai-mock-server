import re

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .generate import generate
from .polish import polish
from .spec import list_operations, load_spec


def _path_to_regex(path):
    return re.sub(r"\{(\w+)\}", r"{\1}", path)


def create_app(spec_path, use_polish=False):
    spec = load_spec(spec_path)
    title = spec.get("info", {}).get("title", "mock api")
    app = FastAPI(title=title)
    ops = list_operations(spec)

    @app.get("/__aimock/routes")
    def routes():
        return [
            {"method": o.method.upper(), "path": o.path, "summary": o.summary}
            for o in ops
        ]

    for op in ops:
        schema = op.schema

        def _handler(op=op, schema=schema):
            body = generate(schema, seed_key=f"{op.method}:{op.path}", spec=spec)
            if use_polish:
                body = polish(body)
            return JSONResponse(content=body, status_code=op.status)

        app.add_api_route(
            op.path,
            _handler,
            methods=[op.method.upper()],
            name=op.operation_id,
        )

    return app
