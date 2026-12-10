# MRKview: inline math as MathML text instead of SVG images

Status: `done`

## Idea

MRKview renders LaTeX-style math (`$...$`, `$$...$$`) to cached SVG files served as `<img>` tags. That is sharp but the math is not text: it cannot be selected or copied, and it depends on a Typst subprocess per expression. Render it as native text in the page instead, using pandoc's MathML writer, without introducing a client-side math library or a TeX engine.

## Before

- `MRKview/src/mrkview/math.py` used pandoc to convert each expression to Typst markup, then `typst compile` to produce a transparent SVG cached as `math-*.svg`.
- `render_markdown()` replaced math with `<img class="math-inline">` / `<img class="math-display">`; `web.py` served those files from `/math/{name}`.
- Typst was required by MRKview only for math; `MRKVIEW_TYPIST` configured the binary.
- `docs/markdown-profile.md` described the viewer path as "Typst → cached SVG".

## Implemented

- `MathRenderer.render()` now feeds each expression to pandoc with the LaTeX reader (`-f latex`) and HTML writer (`-t html --mathml`), wrapped as `\(...\)` for inline math and `\[...\]` for display math. It extracts the single `<math>` element and caches the fragment as `math-*.mathml` under `MRKVIEW_CACHE_DIR`.
- `_rewrite_math()` inlines the cached MathML directly into the page. The `<annotation encoding="application/x-tex">` element keeps the original TeX available for copy/paste and accessibility.
- The `/math/` route and the `typst` config field / `MRKVIEW_TYPIST` override were removed; Typst remains the PDF engine for MRKcompile only.
- `theme.scss` styles `math[display="block"]` and hides `<annotation>`; `theme.css` was regenerated with sass.

## Why MathML rather than a JS math engine

- No new runtime dependency: pandoc is already required by MRKcompile and is the same LaTeX reader both tools use.
- MathML Core is rendered natively by modern browsers using an OpenType math font from the theme's font stack (ending in the `math` generic family), so fractions, radicals, and sub/superscripts get proper mathematical layout without client-side JS.
- The output is real text in the DOM: selectable, copyable, and scalable, while MRKcompile still produces the publication-quality Typst PDF.

## Decisions

- Both tools keep one conversion source of truth: pandoc reads the LaTeX. Only the target differs (Typst for PDF, MathML for the viewer). Exact pixel identity between a browser math engine and the Typst PDF typesetter is not a goal; consistent parse rules and proper math typography are.
- Caching stays deterministic and content-addressed; the fragment filename namespace is unchanged apart from the `.mathml` suffix and a bumped cache version.
- Missing pandoc or a conversion failure still fails loudly for the math content (`math-error` block plus a stderr warning) while the rest of the page renders.
- The Nix `mrkview` package now also puts pandoc on its PATH, since the packaged viewer needs it for math.

## Acceptance criteria

- `$...$` and `$$...$$` render as inline/block MathML in MRKview, with no `<img>` elements for math.
- Math inside code spans or fenced code blocks stays literal.
- No KaTeX, MathJax, xelatex, or other TeX-engine dependency is added; no JS is added to document content.
- `docs/markdown-profile.md`, `MRKview/README.md`, and the root `README.md` describe math as viewable text; the old SVG/Typst viewer path is gone.
- `MRKview/tests/test_math.py` covers inline/display output, the TeX annotation, caching across app restarts, code exclusion, failure modes, and a real-pandoc integration check.

## Verification

`cd MRKview && uv run pytest` passes (19 tests). The root verification suite also passes: `MRKcompile/testfiles` compile.sh completes, and `cd MRKverify && uv run pytest` passes (6 tests).
