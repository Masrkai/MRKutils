# Ideas

This directory holds proposed changes that are not implemented yet, plus the record of ideas that are already done. Status lives in the filename; there is no separate status field to keep in sync.

## Naming convention

Every idea file uses the form:

```text
<slug>-<status>.md
```

- `<slug>`: short, lowercase, hyphenated description of the idea.
- `<status>`: one of the suffixes below.

| Suffix | Meaning |
|---|---|
| `*-unreviewed.md` | Captured and under review. Not yet accepted. |
| `*-pending.md` | Reviewed and accepted, but not implemented yet. |
| `*-done.md` | Implemented and verified. |

`README.md` is this guide and is exempt from the suffix rule.

## Lifecycle

1. Write the idea as `<slug>-unreviewed.md`.
2. When maintainers accept it, rename it to `<slug>-pending.md`.
3. When it is implemented and verified, rename it to `<slug>-done.md`.

Use `git mv` so the file history follows the rename. Do not copy an idea to a new suffix and leave the old file behind.

## Rules

- The suffix is the single source of truth for status.
- Keep the document body coherent with the suffix: an accepted idea moves to `pending`, a finished one to `done` and gets its outcome filled in.
- Keep idea documents focused on one change. If an idea grows into several independent changes, split it into separate files.
- Update the affected project docs in the same change that implements an idea (see `CONTRIBUTING.md`).
