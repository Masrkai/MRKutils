# AGENTS.md — Instructions for AI agents

This repository is a small multi-tool Markdown utility set.

## Mandatory reading

1. Read `README.md` and `CONTRIBUTING.md` before changing anything.
2. Read `docs/frontmatter-spec.md` before touching frontmatter validation/generation.
3. Read `docs/markdown-profile.md` before touching rendering/compile/view behavior.
4. Read `MRKcompile/AGENTS.md` and `MRKcompile/compile/README.md` before touching `MRKcompile/`.

## Rules

- Re-read docs at the start of a task; do not rely on memory.
- Keep docs coherent with behavior in the same change (paths, commands, flags, schema, rules).
- Never contradict project principles (pristine sources, loud failures, one source of truth, deterministic caching, portable paths, small single-purpose tools).
- No MDX and no TeX-engine ecosystem additions.
- Do not auto-add `reviewers`; reviewer sign-off is manual/explicit.

## Verification

Run the relevant checks before finishing:

```bash
cd MRKcompile/testfiles && ../compile/compile.sh
cd MRKview && uv run pytest
cd MRKverify && uv run pytest
```

If a check cannot run, report exactly why.
