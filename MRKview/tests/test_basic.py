from __future__ import annotations

import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from mrkview.config import build_config
from mrkview.web import create_app


def _config(target: Path, **kwargs):
    return build_config(target, cache_dir=target / "cache", **kwargs)


def _fake_mmdc(tmp_path: Path) -> Path:
    script = tmp_path / "fake-mmdc"
    script.write_text(
        f"""#!{sys.executable}
import os
import sys
from pathlib import Path

args = sys.argv[1:]
output_path = None
i = 0
while i < len(args):
    if args[i] == "--output":
        output_path = args[i + 1]
        i += 2
    else:
        i += 1

log = os.environ.get("FAKE_MMDC_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write("x\\n")

Path(output_path).write_text(
    '<svg xmlns="http://www.w3.org/2000/svg"><text>diagram</text></svg>',
    encoding="utf-8",
)
""",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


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
    fake = _fake_mmdc(tmp_path)
    app = create_app(_config(tmp_path, mmdc=str(fake)))
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "Hello" in r.text
    assert "<table>" in r.text
    assert 'class="mermaid"' in r.text
    assert "/static/mermaid.min.js" not in r.text

    match = re.search(r'src="/diagram/([^"]+)"', r.text)
    assert match is not None
    diagram = client.get(f"/diagram/{match.group(1)}")
    assert diagram.status_code == 200
    assert diagram.headers["content-type"].startswith("image/svg+xml")
    assert "<svg" in diagram.text

    r2 = client.get("/view/hello.md")
    assert r2.status_code == 200
    assert "MRKview" in r2.text


def test_plain_page_has_no_diagram(tmp_path: Path) -> None:
    (tmp_path / "plain.md").write_text("# Plain\n", encoding="utf-8")
    app = create_app(_config(tmp_path))
    client = TestClient(app)
    r = client.get("/view/plain.md")
    assert r.status_code == 200
    assert "/diagram/" not in r.text


def test_mermaid_render_is_cached(tmp_path: Path, monkeypatch) -> None:
    log = tmp_path / "mmdc.log"
    monkeypatch.setenv("FAKE_MMDC_LOG", str(log))
    fake = _fake_mmdc(tmp_path)
    (tmp_path / "a.md").write_text("```mermaid\ngraph TD\nA-->B\n```\n", encoding="utf-8")
    app = create_app(_config(tmp_path, mmdc=str(fake)))
    client = TestClient(app)

    assert client.get("/view/a.md").status_code == 200
    assert client.get("/view/a.md").status_code == 200
    assert log.read_text(encoding="utf-8").count("x") == 1


def test_mermaid_failure_is_visible(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("```mermaid\ngraph TD\nA-->B\n```\n", encoding="utf-8")
    app = create_app(_config(tmp_path, mmdc=str(tmp_path / "missing-mmdc")))
    client = TestClient(app)

    r = client.get("/view/a.md")
    assert r.status_code == 200
    assert "mermaid-error" in r.text
    assert "Mermaid render failed" in r.text


def test_static_bundle_is_cacheable(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    app = create_app(_config(tmp_path))
    client = TestClient(app)
    r = client.get("/static/theme.css")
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


def test_sidebar_renders_collapsible_folder_tree(tmp_path: Path) -> None:
    (tmp_path / "root.md").write_text("# Root\n", encoding="utf-8")
    guide = tmp_path / "guide"
    guide.mkdir()
    (guide / "intro.md").write_text("# Intro\n", encoding="utf-8")
    deep = guide / "deep"
    deep.mkdir()
    (deep / "note.md").write_text("# Note\n", encoding="utf-8")

    app = create_app(_config(tmp_path))
    client = TestClient(app)
    r = client.get("/view/guide/deep/note.md")
    assert r.status_code == 200
    assert "<details open><summary>guide</summary>" in r.text
    assert "<details open><summary>deep</summary>" in r.text
    assert 'href="/view/guide/deep/note.md"' in r.text
    assert ">note.md</a>" in r.text

    r2 = client.get("/view/root.md")
    assert r2.status_code == 200
    assert "<details><summary>guide</summary>" in r2.text


def test_sidebar_orders_folders_first_then_files_by_name(tmp_path: Path) -> None:
    for name in ("Zulu.md", "alpha.md"):
        (tmp_path / name).write_text(f"# {name}\n", encoding="utf-8")
    archive = tmp_path / "archive"
    archive.mkdir()
    (archive / "zzz.md").write_text("# Zzz\n", encoding="utf-8")
    nested = archive / "subdir"
    nested.mkdir()
    (nested / "aaa.md").write_text("# Aaa\n", encoding="utf-8")
    (tmp_path / "top").mkdir()
    (tmp_path / "top" / "b.md").write_text("# B\n", encoding="utf-8")

    app = create_app(_config(tmp_path))
    client = TestClient(app)
    r = client.get("/view/alpha.md")
    assert r.status_code == 200

    archive_pos = r.text.index("<summary>archive</summary>")
    top_pos = r.text.index("<summary>top</summary>")
    alpha_pos = r.text.index(">alpha.md</a>")
    zulu_pos = r.text.index(">Zulu.md</a>")
    assert archive_pos < top_pos < alpha_pos < zulu_pos

    subdir_pos = r.text.index("<summary>subdir</summary>")
    zzz_pos = r.text.index(">zzz.md</a>")
    assert subdir_pos < zzz_pos


def test_list_markdown_docs_orders_by_basename(tmp_path: Path) -> None:
    from mrkview.site import list_markdown_docs

    (tmp_path / "b.md").write_text("# B\n", encoding="utf-8")
    nested = tmp_path / "a"
    nested.mkdir()
    (nested / "a.md").write_text("# A\n", encoding="utf-8")

    assert list_markdown_docs(_config(tmp_path)) == ["a/a.md", "b.md"]


def test_dark_theme_stylesheet_is_served(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    app = create_app(_config(tmp_path))
    client = TestClient(app)

    r = client.get("/view/a.md")
    assert r.status_code == 200
    assert 'href="/static/theme.css?v=' in r.text
    assert "<style>" not in r.text

    css = client.get("/static/theme.css")
    assert css.status_code == 200
    assert "--bg: #0d1117" in css.text


def test_empty_state_uses_theme(tmp_path: Path) -> None:
    app = create_app(_config(tmp_path))
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "/static/theme.css?v=" in r.text


def test_asset_path_traversal_blocked(tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "a.md").write_text("# A\n", encoding="utf-8")
    secret = tmp_path / "secret.txt"
    secret.write_text("nope", encoding="utf-8")
    app = create_app(_config(root))
    client = TestClient(app)
    r = client.get("/asset/../secret.txt")
    assert r.status_code in (403, 404)
