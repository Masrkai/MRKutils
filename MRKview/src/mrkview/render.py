from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

from .markdown import MarkdownPage


@dataclass(slots=True)
class TreeEntry:
    name: str
    path: str
    is_dir: bool
    children: list["TreeEntry"] = field(default_factory=list)


def _sort_tree(entry: TreeEntry) -> None:
    entry.children.sort(key=lambda child: (0 if child.is_dir else 1, child.name.casefold(), child.path))
    for child in entry.children:
        if child.is_dir:
            _sort_tree(child)


def _build_tree(docs: list[str]) -> TreeEntry:
    root = TreeEntry(name="", path="", is_dir=True)
    dirs: dict[str, TreeEntry] = {"": root}
    for doc in docs:
        parts = doc.split("/")
        parent = root
        for depth in range(1, len(parts)):
            dir_path = "/".join(parts[:depth])
            node = dirs.get(dir_path)
            if node is None:
                node = TreeEntry(name=parts[depth - 1], path=dir_path, is_dir=True)
                dirs[dir_path] = node
                parent.children.append(node)
            parent = node
        parent.children.append(TreeEntry(name=parts[-1], path=doc, is_dir=False))
    _sort_tree(root)
    return root


def _is_open_ancestor(folder_path: str, current: str) -> bool:
    return current.startswith(folder_path + "/")


def _render_tree(entries: list[TreeEntry], current: str, *, top: bool = True) -> str:
    if not entries:
        return '<li class="muted">(no markdown files)</li>' if top else ""
    items: list[str] = []
    for entry in entries:
        if entry.is_dir:
            opened = " open" if _is_open_ancestor(entry.path, current) else ""
            children = _render_tree(entry.children, current, top=False)
            items.append(
                f'<li class="folder"><details{opened}><summary>{escape(entry.name)}</summary>'
                f"<ul>{children}</ul></details></li>"
            )
        else:
            cls = ' class="active"' if entry.path == current else ""
            items.append(
                f'<li{cls}><a href="/view/{escape(entry.path, quote=True)}">{escape(entry.name)}</a></li>'
            )
    return "\n".join(items)


def render_page(
    *,
    page: MarkdownPage,
    docs: list[str],
    current: str,
    root_name: str,
    theme_url: str,
) -> str:
    nav_html = _render_tree(_build_tree(docs).children, current)

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{escape(page.title)} - MRKview</title>
  <link rel=\"stylesheet\" href=\"{escape(theme_url, quote=True)}\" />
</head>
<body>
  <header>
    <div class=\"brand\">MRKview</div>
    <div class=\"root\">{escape(root_name)}</div>
    <div class=\"meta\">GFM preview</div>
  </header>
  <div class=\"layout\">
    <nav>
      <h2>Files</h2>
      <ul>{nav_html}</ul>
    </nav>
    <main>
      <div class=\"meta\">{escape(current)}</div>
      <article class=\"markdown-body\">{page.html}</article>
    </main>
  </div>
  <script>
    const es = new EventSource('/events');
    es.addEventListener('reload', () => window.location.reload());
  </script>
</body>
</html>"""


def render_empty(root_name: str, *, theme_url: str) -> str:
    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>MRKview</title>
  <link rel=\"stylesheet\" href=\"{escape(theme_url, quote=True)}\" />
</head>
<body>
  <main class=\"empty\">
    <h1>MRKview</h1>
    <p>No markdown files found in {escape(root_name)}.</p>
  </main>
</body>
</html>"""
