from __future__ import annotations

from dataclasses import dataclass

from .model import Finding


@dataclass(frozen=True, slots=True)
class Policy:
    name: str
    strict: bool = False

    def is_failing(self, finding: Finding) -> bool:
        if finding.severity == "error":
            return True
        if self.strict and finding.severity == "warn":
            return True
        return False

    def exit_code(self, findings: list[Finding]) -> int:
        return 1 if any(self.is_failing(f) for f in findings) else 0


DEFAULT_POLICY = Policy(name="v2-default", strict=False)
STRICT_POLICY = Policy(name="v2-strict", strict=True)


def get_policy(strict: bool) -> Policy:
    return STRICT_POLICY if strict else DEFAULT_POLICY
