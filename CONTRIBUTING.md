# Contributing / Maintainer Guide

This repository contains small, single-purpose Markdown utilities. Read this before changing behavior.

## Project map

```text
MRKutils/
  README.md                 # overview + canonical workflow
  CONTRIBUTING.md           # this file
  AGENTS.md                 # instructions for AI agents
  docs/
    frontmatter-spec.md     # S1 schema + V2 policy + modular rule contract
    markdown-profile.md     # shared GFM/extension contract
    ideas/                  # proposed/done ideas; status in filename suffix
  MRKcompile/               # Markdown -> PDF pipeline (pandoc + typst + lua)
  MRKview/                  # browser-based GFM viewer (Python)
  MRKverify/                # frontmatter validator/helpers (Python)
```

`*-old/` directories may exist temporarily during migration/reference and are not the active implementation once replacements are verified.

## Principles

1. **GFM-first contract.** Markdown should remain readable without the toolchain. Shared behavior is defined in `docs/markdown-profile.md`.
2. **Sources stay pristine.** Tools never mutate source Markdown body content except explicit frontmatter commands (`MRKverify fix/sign-review`), which edit only the frontmatter block and default to dry-run/explicit action.
3. **Loud failures, no silent fallbacks.** Errors are reported clearly with non-zero exit where appropriate. Warnings vs failing findings follow the tool's documented policy.
4. **One source of truth per concern.** Frontmatter schema -> `docs/frontmatter-spec.md`. Markdown profile -> `docs/markdown-profile.md`. Compile styling/metadata -> `MRKcompile/compile/`.
5. **Determinism and caching.** Derived outputs/caches are reproducible and versioned where relevant; caches/outputs are git-ignored.
6. **Portable paths / overridable defaults.** Prefer relative paths; expose env/config overrides for machine-specific locations.
7. **Small, single-purpose tools.** Each tool is independently runnable with a stable CLI and focused tests.
8. **No MDX / no TeX-engine ecosystem.** Browser-side JS is allowed only as viewer infrastructure (live reload), not document format.

## Coherence duty

When behavior/structure/CLI changes:
- update the affected tool README in the same change;
- update root `README.md` project map/workflow when paths or commands change;
- update `docs/frontmatter-spec.md` or `docs/markdown-profile.md` when contracts change;
- do not leave stale `*-old` references in active docs.

## Verification

- MRKcompile: `cd MRKcompile/testfiles && ../compile/compile.sh`
- MRKview: `cd MRKview && uv run pytest`
- MRKverify: `cd MRKverify && uv run pytest`

Report what changed, which docs were updated, and verification results.
