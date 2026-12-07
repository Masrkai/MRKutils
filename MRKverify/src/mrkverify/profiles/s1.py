from __future__ import annotations

PROFILE_NAME = "s1"

REQUIRED_FIELDS: tuple[str, ...] = (
    "author",
    "created_date",
    "last_modified_by",
    "contributors",
    "reviewers",
)

STRING_FIELDS: tuple[str, ...] = ("author", "created_date", "last_modified_by")
LIST_STRING_FIELDS: tuple[str, ...] = ("contributors", "reviewers")
DATE_FIELDS: tuple[str, ...] = ("created_date",)
IDENTITY_CATEGORIES: tuple[str, ...] = ("author", "contributors", "reviewers")
KNOWN_IDENTITY_FIELDS: tuple[str, ...] = ("author", "contributors", "reviewers")
