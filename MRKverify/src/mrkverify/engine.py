from __future__ import annotations

from pathlib import Path

from .frontmatter import frontmatter_parse_findings, frontmatter_presence_findings, parse_document
from .model import Document, Finding, Report
from .policy import Policy, get_policy
from .profiles import s1
from .rules import BASE_RULES

PROFILES = {s1.PROFILE_NAME: s1}


def discover_markdown_files(target: str | Path) -> list[Path]:
    p = Path(target)
    if p.is_file():
        return [p]
    if p.is_dir():
        return sorted(path for path in p.rglob("*.md") if path.is_file())
    raise FileNotFoundError(f"target not found: {p}")


def evaluate_document(doc: Document, profile_name: str = "s1") -> list[Finding]:
    if profile_name not in PROFILES:
        raise ValueError(f"unknown profile: {profile_name}")
    findings: list[Finding] = []
    findings.extend(frontmatter_presence_findings(doc))
    findings.extend(frontmatter_parse_findings(doc))
    if doc.has_frontmatter and doc.data is not None and doc.parse_error is None:
        for rule in BASE_RULES:
            findings.extend(rule(doc))
    return findings


def check_paths(paths: list[str | Path], *, profile_name: str = "s1", strict: bool = False) -> tuple[Report, Policy]:
    policy = get_policy(strict)
    report = Report()
    files: list[Path] = []
    for target in paths:
        files.extend(discover_markdown_files(target))
    # de-dup while preserving order
    seen: set[str] = set()
    uniq: list[Path] = []
    for f in files:
        key = str(f.resolve()) if f.exists() else str(f)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(f)

    for path in uniq:
        doc = parse_document(path)
        report.findings.extend(evaluate_document(doc, profile_name=profile_name))
    return report, policy
