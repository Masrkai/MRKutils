from __future__ import annotations

import re
from datetime import date

from ..model import Document, Finding
from ..profiles import s1

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def rule_field_types(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    findings: list[Finding] = []
    for field in s1.STRING_FIELDS:
        if field in doc.data and not isinstance(doc.data[field], str):
            findings.append(
                Finding(
                    severity="error",
                    rule="s1.field-types",
                    file=doc.path,
                    field=field,
                    value=doc.data[field],
                    message=f"field '{field}' must be a string",
                )
            )
    for field in s1.LIST_STRING_FIELDS:
        if field not in doc.data:
            continue
        value = doc.data[field]
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            findings.append(
                Finding(
                    severity="error",
                    rule="s1.field-types",
                    file=doc.path,
                    field=field,
                    value=value,
                    message=f"field '{field}' must be a list of strings",
                )
            )
    return findings


def rule_date_format(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    findings: list[Finding] = []
    for field in s1.DATE_FIELDS:
        value = doc.data.get(field)
        if not isinstance(value, str):
            continue
        if not _DATE_RE.match(value):
            findings.append(
                Finding(
                    severity="error",
                    rule="s1.date-format",
                    file=doc.path,
                    field=field,
                    value=value,
                    message=f"field '{field}' must be ISO date YYYY-MM-DD",
                )
            )
            continue
        try:
            date.fromisoformat(value)
        except ValueError:
            findings.append(
                Finding(
                    severity="error",
                    rule="s1.date-format",
                    file=doc.path,
                    field=field,
                    value=value,
                    message=f"field '{field}' is not a valid calendar date",
                )
            )
    return findings
