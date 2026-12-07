from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Severity = Literal["error", "warn", "info"]


@dataclass(slots=True)
class Finding:
    severity: Severity
    rule: str
    file: str
    message: str
    field: str | None = None
    value: Any = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "rule": self.rule,
            "file": self.file,
            "field": self.field,
            "message": self.message,
            "value": self.value,
        }


@dataclass(slots=True)
class Document:
    path: str
    text: str
    has_frontmatter: bool = False
    frontmatter_text: str | None = None
    data: dict[str, Any] | None = None
    parse_error: str | None = None
    body: str = ""


@dataclass(slots=True)
class Report:
    findings: list[Finding] = field(default_factory=list)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "warn"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "summary": {
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "total": len(self.findings),
            },
            "findings": [f.to_dict() for f in self.findings],
        }
