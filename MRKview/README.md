# MRKview

`MRKview` is a small browser-based Markdown viewer for MRKutils. It renders GitHub-flavored Markdown locally for reading and review.

## Usage

```bash
# from MRKview/
uv run mrkview ../MRKcompile/testfiles
uv run mrkview ../README.md --no-open
uv run mrkview . --host localhost --port 4422
```

## v1 scope

- GFM rendering via `cmarkgfm`
- Directory and single-file mode
- Collapsible folder-tree sidebar; folders come first, then files, each sorted ascending by name (case-insensitive, full path as tie-breaker); the current file's folders are expanded
- Dark theme by default; styles are authored in `static/theme.scss` and compiled to served CSS
- YAML front matter title support
- Mermaid fenced blocks rendered server-side with `mmdc` to cached SVG
- LaTeX-style math (`$...$`, `$$...$$`) converted server-side with pandoc to MathML and inlined as selectable text, not images
- Local asset serving constrained to the served root (safe path handling)
- Live reload via SSE/watchfiles
- Ctrl+C stops the server promptly even with a live-reload connection open

## Prerequisites

`mmdc` (Mermaid CLI) is required only when documents contain ` ```mermaid ` blocks:

```bash
npm install -g @mermaid-js/mermaid-cli
# or, in the Nix dev shell, mermaid-cli is already available
```

`pandoc` is required only when documents contain `$...$` or `$$...$$` math. It must be available locally; no TeX engine or browser-side math library is used. Typst is not needed for viewer math (it is used by MRKcompile for PDF output).

```bash
# in the Nix dev shell, pandoc is already available
```

## Notes

- This is a viewer, not MDX. No JS in document content.
- Compile-specific directives (`/toc`, `/breakpage`) may render as plain text in v1.
- Remote images are rendered by the browser as normal image URLs; local assets are served by MRKview.
- Rendered diagrams are cached by content hash under `~/.cache/mrkview/diagrams`, served with long-lived cache headers. Override the cache with `MRKVIEW_CACHE_DIR`, the CLI with `MMDC`, and the render timeout with `MRKVIEW_MMDC_TIMEOUT`.
- A failed diagram render is shown inline as a `mermaid-error` block and reported on stderr; the rest of the page still renders.
- Math is converted with pandoc's LaTeX reader and HTML writer (`--mathml`). The `<math>` fragment is inlined into the page, so it stays selectable/copyable text and scales without pixelation; the original TeX is kept in a MathML `<annotation>`. Browsers typeset it with an OpenType math font from the theme's font stack (ending in the `math` generic family).
- MathML is cached by content hash and mode as `math-*.mathml` under the same cache directory as diagrams (`~/.cache/mrkview/diagrams` by default, overridable with `MRKVIEW_CACHE_DIR`). Override the binary with `MRKVIEW_PANDOC` and the timeout with `MRKVIEW_MATH_TIMEOUT`.
- Math inside code spans or fenced code blocks is left literal. A failed or unavailable renderer shows a `math-error` block and reports on stderr; the rest of the page still renders.
- `static/theme.scss` is the source of truth for styles. Regenerate the committed CSS after editing it:

  ```bash
  cd src/mrkview/static
  sass --sourcemap=none --style=expanded theme.scss theme.css
  ```
