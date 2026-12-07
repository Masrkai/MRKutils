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
- Basic sidebar/navigation for directory mode
- YAML front matter title support
- Mermaid fenced blocks rendered client-side (pinned vendored asset, loaded only on pages with diagrams)
- Local asset serving constrained to the served root (safe path handling)
- Live reload via SSE/watchfiles
- Ctrl+C stops the server promptly even with a live-reload connection open

## Notes

- This is a viewer, not MDX. No JS in document content.
- Compile-specific directives (`/toc`, `/breakpage`) may render as plain text in v1.
- Remote images are rendered by the browser as normal image URLs; local assets are served by MRKview.
- The vendored Mermaid bundle is served with long-lived cache headers and a versioned URL.
