from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


def run_check(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "mrkverify.cli", "check", *args]
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(SRC) + (os.pathsep + existing if existing else "")
    return subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True, env=env)


def write(p: Path, text: str) -> Path:
    p.write_text(text, encoding="utf-8")
    return p


VALID = """---
author: "Masrkai"
created_date: "2026-10-12"
last_modified_by: "Masrkai"
contributors:
  - "Amina"
reviewers:
  - "Omar"
---

# Title
"""


def test_valid_s1_passes(tmp_path: Path) -> None:
    f = write(tmp_path / "ok.md", VALID)
    r = run_check(str(f))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 error(s)" in r.stdout


def test_missing_frontmatter_warns_default_fails_strict(tmp_path: Path) -> None:
    f = write(tmp_path / "plain.md", "# No frontmatter\n")
    r = run_check(str(f))
    assert r.returncode == 0
    assert "frontmatter.present" in r.stdout
    r2 = run_check(str(f), "--strict")
    assert r2.returncode == 1


def test_malformed_yaml_is_error(tmp_path: Path) -> None:
    f = write(tmp_path / "bad.md", "---\nauthor: [\n---\n\n# x\n")
    r = run_check(str(f))
    assert r.returncode == 1
    assert "frontmatter.yaml-valid" in r.stdout


def test_disjointness_case_whitespace(tmp_path: Path) -> None:
    text = """---
author: "Masrkai"
created_date: "2026-10-12"
last_modified_by: "Masrkai"
contributors:
  - " masrkai "
reviewers: []
---
"""
    f = write(tmp_path / "dup.md", text)
    r = run_check(str(f), "--strict")
    assert r.returncode == 1
    assert "s1.category-disjointness" in r.stdout


def test_unknown_key_and_bad_date(tmp_path: Path) -> None:
    text = """---
author: "Masrkai"
created_date: "2026-2-1"
last_modified_by: "Masrkai"
contributors: []
reviewers: []
extra: "x"
---
"""
    f = write(tmp_path / "bad2.md", text)
    r = run_check(str(f), "--format", "json")
    assert r.returncode == 1
    data = json.loads(r.stdout)
    rules = {f["rule"] for f in data["findings"]}
    assert "s1.unknown-keys" in rules
    assert "s1.date-format" in rules


def test_directory_scan(tmp_path: Path) -> None:
    write(tmp_path / "a.md", VALID)
    write(tmp_path / "b.md", "# no fm\n")
    r = run_check(str(tmp_path), "--format", "json")
    data = json.loads(r.stdout)
    assert data["summary"]["total"] >= 1
    assert any(f["file"].endswith("b.md") for f in data["findings"])
