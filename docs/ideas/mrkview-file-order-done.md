# MRKview: order files by name ascending

Status: `done`

## Idea

The MRKview sidebar should list entries in ascending order by file name.

## Before

`list_markdown_docs()` in `MRKview/src/mrkview/site.py` returned paths from `sorted(root.rglob("*"))`. That sorted by full relative path, so the sidebar was ordered by directory first and only then by file name. Files from different directories were interleaved by path rather than grouped by name.

`render_page()` in `MRKview/src/mrkview/render.py` built a folder tree from that list but preserved its order, so entries were still ordered by full relative path rather than by file name.

## Implemented

- `list_markdown_docs()` now sorts documents by basename (case-insensitive) with the full relative path as a stable tie-breaker.
- `_build_tree()` sorts every folder's children so folders come first, followed by files, each sorted ascending by name (case-insensitive) with the full relative path as a stable tie-breaker.
- Ordering is deterministic across runs and platforms because basename, type (folder/file), and full relative path fully determine the result.

## Decisions

- Folders and files share one ordering rule at each level: folders first, then files.
- Comparison is case-insensitive; the full relative path breaks ties between names that differ only by case.
- The rule applies to the rendered sidebar tree. `list_markdown_docs()` uses basename ordering for any consumer of the flat list.

## Verification

`MRKview/tests/test_basic.py` covers a folder tree with root-level files, nested folders, and mixed case, asserting folders appear before files and each group is sorted ascending. `uv run pytest` passes.
