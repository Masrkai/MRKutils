# MRKverify

`MRKverify` validates Markdown frontmatter against the MRKutils S1 contract (see `../docs/frontmatter-spec.md`).

## Status

- v1: validator (`check`) with modular profile/rules/policy engine.
- v2 (planned): explicit git-assisted `fix` and `sign-review` helpers.

## Usage

```bash
# from MRKverify/
uv run mrkverify check ../MRKcompile/testfiles
uv run mrkverify check ../README.md --strict
uv run mrkverify check . --format json
```

## Policy (V2 default)

- Default: warnings are reported but do not fail; errors fail (exit 1).
- `--strict`: warnings also fail.
- Exit `2`: usage/runtime error.

## Notes

- Validation is read-only.
- Reviewer sign-off is manual by project policy; no auto-added reviewers.
