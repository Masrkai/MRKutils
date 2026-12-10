from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse

from .config import ServeConfig, build_config
from .markdown import render_markdown
from .math import MathRenderer
from .mermaid import MermaidRenderer
from .render import render_empty, render_page
from .site import Forbidden, NotFound, choose_default_doc, list_markdown_docs, read_markdown, resolve_asset
from .watch import ChangeBroker, watch_root

STATIC_DIR = Path(__file__).resolve().parent / "static"


def create_app(config: ServeConfig) -> FastAPI:
    broker = ChangeBroker()
    mermaid = MermaidRenderer(
        cache_dir=config.cache_dir,
        mmdc=config.mmdc,
        timeout=config.mermaid_timeout,
    )
    math = MathRenderer(
        cache_dir=config.cache_dir,
        pandoc=config.pandoc,
        timeout=config.math_timeout,
    )

    theme_path = STATIC_DIR / "theme.css"
    try:
        theme_version = int(theme_path.stat().st_mtime)
    except OSError:
        theme_version = 0
    theme_url = f"/static/theme.css?v={theme_version}"

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        stop = asyncio.Event()
        task = asyncio.create_task(watch_root(config.watch_root, broker, stop))
        try:
            yield
        finally:
            stop.set()
            await task

    app = FastAPI(title="MRKview", lifespan=lifespan)

    @app.get("/static/{name:path}")
    async def static_file(name: str):
        path = (STATIC_DIR / name).resolve()
        if STATIC_DIR.resolve() not in path.parents and path != STATIC_DIR.resolve():
            raise HTTPException(status_code=404)
        if not path.exists() or not path.is_file():
            raise HTTPException(status_code=404)
        return FileResponse(path, headers={"Cache-Control": "public, max-age=31536000, immutable"})

    @app.get("/diagram/{name}")
    async def diagram(name: str):
        path = mermaid.resolve(name)
        if path is None:
            raise HTTPException(status_code=404)
        return FileResponse(
            path,
            media_type="image/svg+xml",
            headers={"Cache-Control": "public, max-age=31536000, immutable"},
        )

    @app.get("/events")
    async def events():
        async def gen():
            last = broker.version
            while True:
                last = await broker.wait(last)
                yield "event: reload\ndata: now\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")

    @app.get("/", response_class=HTMLResponse)
    async def index():
        docs = list_markdown_docs(config)
        default = choose_default_doc(config, docs)
        if not default:
            return HTMLResponse(render_empty(config.root_dir.name, theme_url=theme_url))
        rel, text = read_markdown(config, default)
        page = await render_markdown(text, fallback_title=Path(rel).name, current_rel=rel, mermaid=mermaid, math=math)
        return HTMLResponse(
            render_page(
                page=page,
                docs=docs,
                current=rel,
                root_name=config.root_dir.name,
                theme_url=theme_url,
            )
        )

    @app.get("/view/{doc_path:path}", response_class=HTMLResponse)
    async def view(doc_path: str):
        docs = list_markdown_docs(config)
        try:
            rel, text = read_markdown(config, doc_path)
        except NotFound as e:
            raise HTTPException(status_code=404, detail=str(e)) from e
        except Forbidden as e:
            raise HTTPException(status_code=403, detail=str(e)) from e
        page = await render_markdown(text, fallback_title=Path(rel).name, current_rel=rel, mermaid=mermaid, math=math)
        return HTMLResponse(
            render_page(
                page=page,
                docs=docs,
                current=rel,
                root_name=config.root_dir.name,
                theme_url=theme_url,
            )
        )

    @app.get("/asset/{asset_path:path}")
    async def asset(asset_path: str):
        try:
            path = resolve_asset(config, asset_path)
        except NotFound as e:
            raise HTTPException(status_code=404, detail=str(e)) from e
        except Forbidden as e:
            raise HTTPException(status_code=403, detail=str(e)) from e
        return FileResponse(path)

    @app.get("/{full_path:path}")
    async def fallback(full_path: str, request: Request):
        # convenience: allow direct /foo.md and direct asset links relative to root
        if not full_path:
            return await index()
        if (
            full_path.startswith("view/")
            or full_path.startswith("asset/")
            or full_path.startswith("static/")
            or full_path.startswith("diagram/")
            or full_path.startswith("math/")
        ):
            raise HTTPException(status_code=404)
        p = Path(full_path)
        if p.suffix.lower() in {".md", ".markdown"}:
            return await view(full_path)
        try:
            path = resolve_asset(config, full_path)
        except (NotFound, Forbidden) as e:
            raise HTTPException(status_code=404, detail=str(e)) from e
        return FileResponse(path)

    return app


def app_from_target(target: str) -> FastAPI:
    return create_app(build_config(target))
