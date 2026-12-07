from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from mrkview.config import build_config
from mrkview.web import create_app


def test_render_file_and_index(tmp_path: Path) -> None:
    md = tmp_path / "hello.md"
    md.write_text("""---
title: Hello
---

# Hello

| a | b |
|---|---|
| 1 | 2 |

```mermaid
graph TD
A-->B
```
""", encoding="utf-8")
    app = create_app(build_config(tmp_path))
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "Hello" in r.text
    assert "<table>" in r.text
    assert "class=\"mermaid\"" in r.text
    assert "/static/mermaid.min.js?v=" in r.text

    r2 = client.get("/view/hello.md")
    assert r2.status_code == 200
    assert "MRKview" in r2.text


def test_mermaid_bundle_only_loaded_when_needed(tmp_path: Path) -> None:
    (tmp_path / "plain.md").write_text("# Plain\n", encoding="utf-8")
    app = create_app(build_config(tmp_path))
    client = TestClient(app)
    r = client.get("/view/plain.md")
    assert r.status_code == 200
    assert "/static/mermaid.min.js" not in r.text


def test_static_bundle_is_cacheable(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    app = create_app(build_config(tmp_path))
    client = TestClient(app)
    r = client.get("/static/mermaid.min.js")
    assert r.status_code == 200
    assert "immutable" in r.headers["cache-control"]


def test_cli_sets_graceful_shutdown_timeout(tmp_path: Path, monkeypatch) -> None:
    from mrkview import cli

    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    captured: dict = {}

    def fake_run(*args, **kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(cli.uvicorn, "run", fake_run)
    assert cli.main([str(tmp_path), "--no-open"]) == 0
    assert captured["timeout_graceful_shutdown"] == 1


def test_asset_path_traversal_blocked(tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "a.md").write_text("# A\n", encoding="utf-8")
    secret = tmp_path / "secret.txt"
    secret.write_text("nope", encoding="utf-8")
    app = create_app(build_config(root))
    client = TestClient(app)
    r = client.get("/asset/../secret.txt")
    assert r.status_code in (403, 404)
