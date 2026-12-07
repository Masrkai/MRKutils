from __future__ import annotations

import unicodedata

from ..model import Document, Finding
from ..profiles import s1


def normalize_name(value: str) -> str:
    normalized = unicodedata.normalize("NFC", value).strip()
    normalized = " ".join(normalized.split())
    return normalized.casefold()


def _iter_category_names(doc: Document) -> list[tuple[str, str, str]]:
    # (category, original, normalized)
    out: list[tuple[str, str, str]] = []
    if doc.data is None:
        return out
    for field in s1.IDENTITY_CATEGORIES:
        value = doc.data.get(field)
        if isinstance(value, str):
            out.append((field, value, normalize_name(value)))
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, str):
                    out.append((field, item, normalize_name(item)))
    return out


def rule_category_disjointness(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    seen: dict[str, tuple[str, str]] = {}  # normalized -> (category, original)
    findings: list[Finding] = []
    for category, original, normalized in _iter_category_names(doc):
        if not normalized:
            findings.append(
                Finding(
                    severity="warn",
                    rule="s1.category-disjointness",
                    file=doc.path,
                    field=category,
                    value=original,
                    message=f"empty name in '{category}'",
                )
            )
            continue
        prev = seen.get(normalized)
        if prev is None:
            seen[normalized] = (category, original)
            continue
        prev_cat, prev_original = prev
        if prev_cat == category:
            # duplicate within same category (esp. reviewers/contributors) - warn
            if category != "author":
                findings.append(
                    Finding(
                        severity="warn",
                        rule="s1.category-disjointness",
                        file=doc.path,
                        field=category,
                        value=original,
                        message=f"name '{original}' appears more than once in '{category}'",
                    )
                )
            continue
        findings.append(
            Finding(
                severity="warn",
                rule="s1.category-disjointness",
                file=doc.path,
                field=category,
                value=original,
                message=(
                    f"name '{original}' conflicts with '{prev_original}' in '{prev_cat}'; "
                    "names must be unique across author/contributors/reviewers"
                ),
            )
        )
    return findings


def rule_last_modified_known(doc: Document) -> list[Finding]:
    if not doc.has_frontmatter or doc.data is None:
        return []
    value = doc.data.get("last_modified_by")
    if not isinstance(value, str):
        return []
    normalized = normalize_name(value)
    known = {n for _, _, n in _iter_category_names(doc) if n}
    if normalized in known:
        return []
    return [
        Finding(
            severity="warn",
            rule="s1.last-modified-known",
            file=doc.path,
            field="last_modified_by",
            value=value,
            message="last_modified_by does not match any known identity in author/contributors/reviewers",
        )
    ]
