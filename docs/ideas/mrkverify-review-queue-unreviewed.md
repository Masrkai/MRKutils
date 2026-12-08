# MRKverify: show only files the current git user may review

Status: `unreviewed`

## Idea

After a check run, MRKverify should support displaying only the files that actually need review. A file is put on the review list when the current git user is neither its `author` nor one of its `contributors`.

This keeps people from being asked to sign off on their own work and narrows a large check output down to the files a given person can review.

## Current behavior

`check` validates every discovered Markdown file and prints all findings. It is read-only and does not look at git identity.

- `discover_markdown_files()` in `MRKverify/src/mrkverify/engine.py` finds the files.
- `cmd_check()` in `MRKverify/src/mrkverify/cli.py` prints every finding plus a summary.
- `author` and `contributors` are parsed into `Document.data` in `MRKverify/src/mrkverify/frontmatter.py`.

## Proposed behavior

- Add a review-queue mode (for example `mrkverify review-queue <paths>` or `mrkverify check <paths> --needs-review`).
- Determine the current git user, for example from `git config user.name` (with `user.email` as an optional fallback/mapping).
- For each checked file, read `author` and `contributors` from frontmatter.
- Show a file only when the current git user is not the `author` and not in `contributors`.
- Files with missing or unparseable frontmatter have no known identity and should be surfaced rather than silently dropped.
- Keep the mode read-only. It selects and reports files; it must not add `reviewers` or change any file.

## Identity matching

Reuse the normalization defined in `docs/frontmatter-spec.md` (NFC, trim, collapse internal whitespace, casefold) instead of inventing a second comparison rule. That spec stays the single source of truth for identity equality.

## Open questions

- Command shape: separate `review-queue` subcommand or a `--needs-review` flag on `check`?
- Should the queue also skip files where the git user is already listed in `reviewers`?
- What should happen when the git user cannot be determined? Fail loudly, or report that identity is unknown?
- How should a git email map to the names used in frontmatter? Names and emails are not the same identifier.
- Should the output list clean files too, or only files with review-eligible findings?

## Acceptance criteria

- The current git user is resolved from git configuration.
- A file authored or contributed to by the current user is excluded from the review list.
- A file the current user did not author or contribute to is included.
- Missing/unparseable frontmatter is handled explicitly, not silently skipped.
- The mode remains read-only and does not auto-add reviewers.
- Existing check behavior is unchanged when the mode is not used.
