from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from mrkview.config import build_config
from mrkview.web import create_app


def _config(target: Path, *, pandoc: Path):
    return build_config(target, cache_dir=target / "cache", pandoc=str(pandoc))


def _fake_pandoc(tmp_path: Path) -> Path:
    shebang = f"#!{sys.executable}\n"
    body = r'''
import os
import re
import sys
from html import escape

source = sys.stdin.read().strip()
log = os.environ.get("FAKE_PANDOC_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write("x\n")

match = re.fullmatch(r"\\\((.*)\\\)|\\\[(.*)\\\]", source, re.DOTALL)
if not match:
    print(source)
    raise SystemExit(0)

display = match.group(2) is not None
expr = (match.group(2) if display else match.group(1)).replace("CONVERT", "done")
safe = escape(expr, quote=False)
kind = "block" if display else "inline"
print(
    f'<p><math display="{kind}"><semantics><mi>{safe}</mi>'
    f'<annotation encoding="application/x-tex">{safe}</annotation>'
    f'</semantics></math></p>'
)
'''
    script = tmp_path / "fake-pandoc"
    script.write_text(shebang + body, encoding="utf-8")
    script.chmod(0o755)
    return script


def _failing_pandoc(tmp_path: Path) -> Path:
    script = tmp_path / "failing-pandoc"
    script.write_text(
        f"""#!{sys.executable}
import sys
print("bad math input", file=sys.stderr)
raise SystemExit(1)
""",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def test_inline_and_display_math_render(tmp_path: Path) -> None:
    (tmp_path / "math.md").write_text(
        "Inline $x^2$ and display:\n\n$$E = mc^2$$\n", encoding="utf-8"
    )
    app = create_app(_config(tmp_path, pandoc=_fake_pandoc(tmp_path)))
    client = TestClient(app)

    r = client.get("/view/math.md")
    assert r.status_code == 200
    assert '<math display="inline"' in r.text
    assert '<math display="block"' in r.text
    assert 'annotation encoding="application/x-tex"' in r.text
    assert "x^2" in r.text
    assert "E = mc^2" in r.text
    assert '<img class="math-' not in r.text


def test_math_uses_pandoc_conversion(tmp_path: Path) -> None:
    (tmp_path / "math.md").write_text("$CONVERT$\n", encoding="utf-8")
    app = create_app(_config(tmp_path, pandoc=_fake_pandoc(tmp_path)))
    client = TestClient(app)

    r = client.get("/view/math.md")
    assert r.status_code == 200
    assert "done" in r.text
    assert "CONVERT" not in r.text


def test_math_render_is_cached(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pandoc_log = tmp_path / "pandoc.log"
    monkeypatch.setenv("FAKE_PANDOC_LOG", str(pandoc_log))
    (tmp_path / "math.md").write_text("$x^2$\n", encoding="utf-8")
    config = _config(tmp_path, pandoc=_fake_pandoc(tmp_path))

    for app in (create_app(config), create_app(config)):
        client = TestClient(app)
        assert client.get("/view/math.md").status_code == 200

    assert pandoc_log.read_text(encoding="utf-8").count("x") == 1
    assert list((tmp_path / "cache").glob("math-*.mathml"))


def test_math_in_code_stays_literal(tmp_path: Path) -> None:
    (tmp_path / "code.md").write_text(
        "Inline `$x$` is code.\n\n```\n$y$\n```\n", encoding="utf-8"
    )
    app = create_app(_config(tmp_path, pandoc=_fake_pandoc(tmp_path)))
    client = TestClient(app)

    r = client.get("/view/code.md")
    assert r.status_code == 200
    assert "<math" not in r.text
    assert "$x$" in r.text
    assert "$y$" in r.text


@pytest.mark.parametrize("missing", [True, False])
def test_math_failure_is_visible(tmp_path: Path, *, missing: bool) -> None:
    (tmp_path / "math.md").write_text("Before $x^2$ after.\n", encoding="utf-8")
    pandoc = tmp_path / "missing-pandoc" if missing else _failing_pandoc(tmp_path)
    app = create_app(_config(tmp_path, pandoc=pandoc))
    client = TestClient(app)

    r = client.get("/view/math.md")
    assert r.status_code == 200
    assert "Before" in r.text and "after." in r.text
    assert "math-error" in r.text
    if missing:
        assert "pandoc not found" in r.text
    else:
        assert "bad math input" in r.text


@pytest.mark.skipif(shutil.which("pandoc") is None, reason="requires local pandoc")
def test_math_renders_with_real_pandoc(tmp_path: Path) -> None:
    (tmp_path / "math.md").write_text(
        r"Inline $x^2$ and display:" + "\n\n" + r"$$\sum_{i=1}^n i$$" + "\n",
        encoding="utf-8",
    )
    app = create_app(_config(tmp_path, pandoc=Path("pandoc")))
    client = TestClient(app)

    r = client.get("/view/math.md")
    assert r.status_code == 200
    assert "math-error" not in r.text
    assert '<math display="inline"' in r.text
    assert '<math display="block"' in r.text
    assert "x^2" in r.text
    assert r"\sum_{i=1}^n i" in r.text
