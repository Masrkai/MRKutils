from __future__ import annotations

from ..model import Document, Finding
from ..profiles import s1


def rule_unknown_keys(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    allowed = set(s1.REQUIRED_FIELDS)
    findings: list[Finding] = []
    for key in doc.data.keys():
        if key not in allowed:
            findings.append(
                Finding(
                    severity="warn",
                    rule="s1.unknown-keys",
                    file=doc.path,
                    field=key,
                    message=f"unknown frontmatter key '{key}' (S1 allows but does not define it)",
                )
            )
    return findings
