from __future__ import annotations

from ..model import Document, Finding
from ..profiles import s1


def rule_required_fields(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    findings: list[Finding] = []
    for field in s1.REQUIRED_FIELDS:
        if field not in doc.data:
            findings.append(
                Finding(
                    severity="warn",
                    rule="s1.required-fields",
                    file=doc.path,
                    field=field,
                    message=f"missing required field '{field}'",
                )
            )
    return findings
