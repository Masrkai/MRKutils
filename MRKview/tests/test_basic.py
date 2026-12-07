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

    r2 = client.get("/view/hello.md")
    assert r2.status_code == 200
    assert "MRKview" in r2.text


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
