from __future__ import annotations

import argparse
import threading
import webbrowser

import uvicorn

from .config import build_config
from .web import create_app


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mrkview", description="View Markdown files in a browser (GFM)")
    p.add_argument("path", nargs="?", default=".", help="Markdown file or directory to serve")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=4422)
    p.add_argument("--no-open", action="store_true", help="Do not open a browser")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = build_config(args.path)
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}")
        return 2

    app = create_app(config)
    url = f"http://{args.host}:{args.port}"
    print(f"MRKview serving {config.target}")
    print(f"URL: {url}")
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        log_level="warning",
        timeout_graceful_shutdown=1,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
