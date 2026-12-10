# MRKview: render math with local Typst instead of a JS math engine

Status: `done`

## Idea

MRKview currently shows LaTeX-style math (`$...$`, `$$...$$`) as literal text. Add math rendering to the viewer using the already-endorsed local toolchain — pandoc plus Typst — rather than pulling in a TeX/JS math engine such as KaTeX or MathJax.

The motivating question: math is already rendered in MRKcompile by converting LaTeX math to Typst through pandoc, and Typst is an endorsed ecosystem. Can the viewer reuse that same local-system path instead of adding an out-of-scope dependency?

## Before

- MRKview converts Markdown with `cmarkgfm.github_flavored_markdown_to_html()` in `MRKview/src/mrkview/markdown.py`. cmark-gfm has no math extension, so `$...$` and `$$...$$` fall through as plain text.
- `MRKview/src/mrkview/render.py` injects only the SSE live-reload `<script>`; there is no math CSS or JS in `MRKview/src/mrkview/static/` and no KaTeX/MathJS dependency in `MRKview/pyproject.toml`.
- MRKcompile enables math via pandoc reader options in `MRKcompile/compile/compile.sh` (`tex_math_single_backslash+tex_math_double_backslash+tex_math_dollars`) and outputs Typst with `--pdf-engine=typst`. Pandoc converts LaTeX math to Typst math natively.
- `docs/markdown-profile.md` listed LaTeX-style math as compile-only and named TeX engines (xelatex, katex runtime as a required platform choice) as out of scope. `README.md` endorses Typst/pandoc but not TeX engines.

## Implemented

- Added `MRKview/src/mrkview/math.py` with `MathRenderer`: pandoc converts each LaTeX expression to Typst markup (`markdown+tex_math_dollars` reader, `typst` writer), then `typst compile` renders it to a transparent SVG in the dark-theme foreground color.
- `render_markdown()` detects `$...$` and `$$...$$` in rendered text nodes and replaces them with `<img>` tags; math inside `<code>`/`<pre>` stays literal. `web.py` serves the SVGs from `/math/{name}` with long-lived cache headers.
- Cached by content hash and inline/display mode in the same overridable directory as diagrams (`MRKVIEW_CACHE_DIR`). Config adds `MRKVIEW_PANDOC`, `MRKVIEW_TYPIST`, and `MRKVIEW_MATH_TIMEOUT` overrides; no dependency changes and no JS in document content.
- Missing or failing tooling produces a `math-error` block plus a stderr warning while the rest of the page renders.
- Math is now a shared construct in `docs/markdown-profile.md`; `MRKview/README.md` and the root `README.md` document the prerequisites and behavior.
- Added `MRKview/src/mrkview/static/` rules for inline/display images and error blocks, regenerated into the committed `theme.css`.

## Why local Typst rather than a JS math engine

- Typst and pandoc are already endorsed and already required to compile PDFs; no new runtime ecosystem is introduced.
- It avoids the documented "no TeX-engine ecosystem" rule that rules out KaTeX/MathJax as a required platform choice.
- Compile and view converge on one conversion path (pandoc LaTeX math -> Typst), supporting the one-source-of-truth principle.

## Decisions

- Tools are required only when a page contains math; missing binaries fail loudly for the math content (inline `math-error` + stderr warning) without corrupting the rest of the page.
- Pandoc handles LaTeX -> Typst conversion per expression, so Typst's dialect stays an implementation detail. Rendered SVGs are cached by hash and mode, so interactive preview reuses prior work.
- SVG is rendered with a transparent page and the dark-theme foreground color; CSS sizes inline math to the text and centers display math. No client-side math JS is added.
- Unrenderable math follows the compile policy: warn and show the failure inline rather than fail the page.
- Math reuses the diagram cache directory but has its own `math-` filename namespace and version constant.

## Acceptance criteria

- `$...$` (inline) and `$$...$$` (display) render as math in MRKview.
- Rendering uses local pandoc/Typst; no KaTeX, MathJax, xelatex, or other TeX-engine dependency is added.
- No JS is added to document content; sources remain pristine and all generated output goes to an ignored, overridable cache.
- Missing renderer tooling produces a clear, loud failure for the math content without corrupting the rest of the page.
- `docs/markdown-profile.md`, `MRKview/README.md`, and the root `README.md` are updated in the same change that implements this, reflecting math as a shared construct.
- `MRKview` tests cover inline and display math rendering and the cache behavior.

## Verification

`MRKview/tests/test_math.py` uses fake pandoc/typst binaries for deterministic checks (conversion path, caching, code-span exclusion, failure modes, path safety) and adds a real-tool integration test when `pandoc` and `typst` are present. `uv run pytest` passes (20 tests).
