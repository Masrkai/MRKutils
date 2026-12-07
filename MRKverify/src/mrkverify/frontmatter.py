from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from .model import Document, Finding

_FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(?P<block>.*?)(?:\r?\n)(?:---|\.\.\.)[ \t]*(?:\r?\n|$)", re.DOTALL)


def parse_document(path: str | Path) -> Document:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    doc = Document(path=str(p), text=text, body=text)
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return doc

    doc.has_frontmatter = True
    doc.frontmatter_text = m.group("block")
    doc.body = text[m.end() :]
    try:
        loaded = yaml.safe_load(doc.frontmatter_text)
    except yaml.YAMLError as exc:
        doc.parse_error = str(exc).splitlines()[0]
        return doc

    if loaded is None:
        doc.data = {}
        return doc
    if not isinstance(loaded, dict):
        doc.parse_error = f"frontmatter must be a YAML mapping, got {type(loaded).__name__}"
        return doc

    # normalize keys to strings but keep original key text when possible
    data: dict[str, Any] = {}
    for k, v in loaded.items():
        if isinstance(k, str):
            data[k] = v
        else:
            data[str(k)] = v
    doc.data = data
    return doc


def frontmatter_presence_findings(doc: Document) -> list[Finding]:
    if doc.has_frontmatter:
        return []
    return [Finding(severity="warn", rule="frontmatter.present", file=doc.path, message="missing YAML frontmatter block at start of file")]


def frontmatter_parse_findings(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.parse_error is None:
        return []
    return [Finding(severity="error", rule="frontmatter.yaml-valid", file=doc.path, message=f"invalid frontmatter YAML: {doc.parse_error}")]
