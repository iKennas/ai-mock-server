import argparse
import sys

import uvicorn

from .server import create_app


def _serve(args):
    app = create_app(args.spec, use_polish=args.polish)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="aimock",
        description="mock server from an OpenAPI spec",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("serve", help="start the mock server")
    s.add_argument("spec", help="openapi yaml/json path")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.add_argument(
        "--polish",
        action="store_true",
        help="run responses through an LLM stub for nicer strings",
    )
    s.set_defaults(fn=_serve)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
