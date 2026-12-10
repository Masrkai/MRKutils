# MRKutils

Small, single-purpose Markdown utilities for documentation workflows.

This repo exists because plain Markdown is convenient to write and review, but real documentation needs reliable rendering, PDF output, and a lightweight review/sign-off workflow.

## Tools

| Tool | Purpose |
|---|---|
| [`MRKcompile/`](MRKcompile/) | Markdown -> PDF pipeline (pandoc + Typst + Mermaid/Lua).
| [`MRKview/`](MRKview/) | Browser-based GFM viewer (local preview, dir/file mode).
| [`MRKverify/`](MRKverify/) | Frontmatter validation / review workflow (S1 + V2 modular).

## Choices

Endorsed ecosystems:

- Typst
- Mermaid / PUML
- Lua
- pandoc

Not endorsed ecosystems:

- xelatex, katex, and other TeX engines

> Reason: huge distribution, slow, outdated for this use case.

- MDX (Markdown with JSX)

> Reason: JS-heavy document formats add complexity and risk surface for documentation. Browser-side JS is allowed only as viewer infrastructure (live reload), not in document content.

>! Note, even if i personally endore an eco system that doesn't mean i don't cratique how it's built or used, I won't assure that everything i endorse is used but it was a list of which I was seeing what can be done right and what can be done wrong (for my usecase ofc idk if it's also other's usecases will see in the future)

## Markdown profile

The shared contract is documented in [`docs/markdown-profile.md`](docs/markdown-profile.md).

Baseline: GitHub-Flavored Markdown (GFM), with support/expectations for tables, task lists, anchors, fenced Mermaid blocks, LaTeX math (`$...$`, `$$...$$`), local/remote images, and YAML front matter. Compile-specific extensions (`/toc`, page-break directives, pandoc/typst table handling) are documented there.

## Canonical workflow

1. **Write** Markdown (GFM).
2. **Preview** locally:

   ```bash
   cd MRKview
   uv run mrkview ../MRKcompile/testfiles --no-open
   ```

     Mermaid blocks require `mmdc`; LaTeX math requires local `pandoc`, which converts it to MathML that is inlined as selectable text. Mermaid is rendered server-side to SVG (see [`MRKview/README.md`](MRKview/README.md)).

3. **Compile PDF**:

   ```bash
   cd MRKcompile/testfiles
   ../compile/compile.sh
   # or: ../compile/compile.sh 01-basic.md
   # or: ../compile/compile.sh -l test-list.txt
   ```

4. **Validate frontmatter** (review/sign-off workflow):

   ```bash
   cd MRKverify
   uv run mrkverify check ../MRKcompile/testfiles
   uv run mrkverify check ../MRKcompile/testfiles --strict
   ```

## Frontmatter / review system

The frontmatter contract is defined in [`docs/frontmatter-spec.md`](docs/frontmatter-spec.md) (S1 base profile, V2 default policy, modular rules).

Base schema:

```yaml
---
author: "Masrkai"
created_date: "2026-10-12"
last_modified_by: "Masrkai"
contributors:
  - "Name"
reviewers:
  - "Name"
---
```

Rule: no name may appear across multiple categories (`author`, `contributors`, `reviewers`) in a single file. Every name must be unique to one category.

- `author`: created the original work/draft.
- `contributors`: made substantive textual/structural/functional changes after creation (not trivial whitespace/formatting/linting).
- `reviewers`: read/reviewed but did not contribute.

Automation boundary: `author`, `created_date`, `last_modified_by`, and `contributors` can be assisted by tooling. **Reviewers are manual sign-off** and must not be auto-added.

## Project docs

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — principles and project map
- [`AGENTS.md`](AGENTS.md) — instructions for AI agents
- [`docs/frontmatter-spec.md`](docs/frontmatter-spec.md) — frontmatter schema/policy
- [`docs/markdown-profile.md`](docs/markdown-profile.md) — Markdown/render/compile contract
- [`docs/ideas/`](docs/ideas/) — proposed/done ideas and the filename status convention
- [`MRKcompile/README.md`](MRKcompile/README.md) — compile pipeline details
