# Markdown Profile (MRKutils)

This document defines the shared Markdown contract used by MRKutils tools. It is the reference for compile/view parity.

## Baseline

- **GitHub-Flavored Markdown (GFM)** is the authoring baseline.
- Documents should be readable as plain Markdown without the toolchain.

## Supported / expected constructs (shared)

| Construct | Status | Notes |
|---|---|---|
| Headings + anchors | supported | GitHub-style anchors; viewers should generate stable anchors. |
| Paragraphs, emphasis, lists | supported | Standard GFM. |
| Task lists | supported | `- [ ]` / `- [x]`. |
| Tables (pipe tables) | supported | Standard pipe tables with `---` separator row. |
| Fenced code blocks | supported | Language tag used for highlighting when available. |
| Mermaid fences | supported | ` ```mermaid ` fences rendered as diagrams (compile: `mmdc` → PDF; view: server-side `mmdc` → cached SVG). |
| LaTeX-style math (`$...$`, `$$...$$`) | supported | Both tools read the LaTeX with pandoc. Compile: pandoc → Typst → PDF. View: pandoc → MathML, inlined into the page as selectable text (no images). |
| Local images/assets | supported | Relative paths resolved safely; compile rewrites for resolved tree. |
| Remote images (`http(s)`) | supported | Compile downloads/caches; view may render directly (browser) but must not leak unsafe local files. |
| YAML front matter | supported | Parsed per `docs/frontmatter-spec.md`; may be used for title/nav/metadata. |

## Compile-only / compile-specific extensions (MRKcompile)

These are recognized by the MRKcompile pipeline:

| Construct | Behavior |
|---|---|
| `/toc` | Expanded to Typst TOC by `directives_filter.lua` (also `toc: true` frontmatter). |
| `/breakpage`, `/newpage`, `/pagebreak` | Expanded to Typst page break. |
| Pandoc/Typst table conversion | Pipe tables converted to native Typst tables by `table_filter.lua`. |
| Image path rewrite/caching | `asset_path_processor.sh`, `image_processor.sh`. |

MRKview may ignore compile directives visually or render them as plain text in v1; parity for directives is not required unless explicitly implemented.

## Out of scope

- MDX / JSX-in-Markdown.
- TeX engine ecosystems (xelatex, katex runtime dependency as a required platform choice, etc.). Math uses pandoc's LaTeX-math reader: Typst renders the PDF, and the viewer inlines native MathML that the browser typesets with an OpenType math font. No TeX engine or browser-side math library is used.
- JavaScript-dependent document formats. JS is allowed only as viewer infrastructure (live reload), not in document content.

## Portability rules

- Prefer relative asset paths.
- Keep sources pristine; tools write derived output to ignored directories (`PDF/`, `.cache/`, `resolved/` when debugging). MRKview's diagram cache defaults to `~/.cache/mrkview/diagrams` and is overridable with `MRKVIEW_CACHE_DIR`.
- Use one source of truth per concern (frontmatter spec, compile preamble/metadata, viewer config).
