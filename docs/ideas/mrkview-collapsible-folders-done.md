# MRKview: files and collapsible folders

Status: `done`

## Idea

The MRKview sidebar should show a folder tree instead of a flat path list, with folders that can be collapsed and expanded.

## Before

`list_markdown_docs()` in `MRKview/src/mrkview/site.py` returned a flat list of relative paths.

`render_page()` in `MRKview/src/mrkview/render.py` rendered that flat list as `<li><a href="/view/{path}">{path}</a></li>`. Each entry showed its full relative path, with no folder grouping or collapsing.

## Implemented

- Grouped documents into a nested tree by directory.
- Rendered folders as collapsible `<details>` / `<summary>` sections and files as links to `/view/<path>`.
- Kept the active file highlighted and opened its ancestor folders.
- Used native HTML so collapsing works without document-content JavaScript.
- Preserved safe path handling and HTML escaping for links and labels.

## Decisions

- Folders start collapsed, except ancestors of the current document, which render open so the active file is visible.
- Empty folders are not shown, since only Markdown files are discovered.
- The root folder is not shown as a folder; top-level entries sit directly under "Files".
- Discovery order is normalized by the tree builder: folders first, then files, each sorted ascending by name as implemented in `mrkview-file-order-done.md`.

## Verification

`MRKview/tests/test_basic.py` covers the nested tree, open ancestors, and basename labels. `uv run pytest` passes.
