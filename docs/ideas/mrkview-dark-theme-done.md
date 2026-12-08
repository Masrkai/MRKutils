# MRKview: dark theme by default

Status: `done`

## Idea

MRKview should use a dark theme by default instead of the previous light theme.

## Before

`render_page()` in `MRKview/src/mrkview/render.py` embedded CSS with a hardcoded light palette:

```css
:root { --bg:#fff; --fg:#1f2328; --muted:#656d76; --border:#d0d7de; --link:#0969da; --code:#f6f8fa; }
```

Styles were written directly as CSS in the Python template, with no SCSS source or build step.

## Implemented

- Made dark the default palette.
- Moved styling into `MRKview/src/mrkview/static/theme.scss`.
- Defined the palette once with SCSS variables and derived component colors from it.
- Compiled the SCSS to `theme.css` ahead of time and served it statically with a cache-busting version; nothing compiles at request time.
- Styled the page chrome, markdown body, tables, code blocks, blockquotes, and empty state for dark mode.
- Set the Mermaid theme to `dark`.

## Decisions

- Dark is the only theme for now; no light toggle or `prefers-color-scheme` handling.
- The compiled `theme.css` is committed alongside the SCSS source.
- Regenerate it with:

  ```bash
  cd MRKview/src/mrkview/static
  sass --sourcemap=none --style=expanded theme.scss theme.css
  ```

## Verification

`MRKview/tests/test_basic.py` covers the linked dark stylesheet, the served `theme.css`, and the empty state. `uv run pytest` passes.
