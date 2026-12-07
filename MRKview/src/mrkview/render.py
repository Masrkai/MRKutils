from __future__ import annotations

from html import escape

from .markdown import MarkdownPage


def render_page(
    *, page: MarkdownPage, docs: list[str], current: str, root_name: str, mermaid_url: str | None = None
) -> str:
    nav_items = []
    for doc in docs:
        cls = " class=\"active\"" if doc == current else ""
        nav_items.append(f'<li{cls}><a href="/view/{escape(doc, quote=True)}">{escape(doc)}</a></li>')
    nav_html = "\n".join(nav_items) if nav_items else '<li class="muted">(no markdown files)</li>'

    mermaid_html = ""
    if page.has_mermaid and mermaid_url:
        mermaid_html = (
            f'  <script src="{escape(mermaid_url, quote=True)}"></script>\n'
            "  <script>mermaid.initialize({ startOnLoad: true, securityLevel: 'strict' });</script>\n"
        )

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{escape(page.title)} - MRKview</title>
  <style>
    :root {{ --bg:#fff; --fg:#1f2328; --muted:#656d76; --border:#d0d7de; --link:#0969da; --code:#f6f8fa; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; font: 15px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; color:var(--fg); background:var(--bg); }}
    header {{ padding:10px 16px; border-bottom:1px solid var(--border); display:flex; gap:12px; align-items:center; position:sticky; top:0; background:#fff; z-index:2; }}
    header .brand {{ font-weight:700; }} header .root {{ color:var(--muted); font-size:13px; }}
    .layout {{ display:flex; min-height: calc(100vh - 48px); }}
    nav {{ width:280px; border-right:1px solid var(--border); padding:12px; overflow:auto; }}
    nav h2 {{ margin:4px 0 8px; font-size:13px; color:var(--muted); text-transform:uppercase; letter-spacing:.03em; }}
    nav ul {{ list-style:none; padding:0; margin:0; }}
    nav li a {{ display:block; padding:4px 6px; color:var(--fg); text-decoration:none; border-radius:6px; word-break:break-word; }}
    nav li a:hover {{ background:#f6f8fa; }}
    nav li.active a {{ background:#ddf4ff; color:var(--link); font-weight:600; }}
    main {{ flex:1; padding:24px 32px; max-width: 1100px; }}
    .markdown-body h1,.markdown-body h2 {{ border-bottom:1px solid #d8dee4; padding-bottom:.3em; }}
    .markdown-body a {{ color:var(--link); }}
    .markdown-body pre {{ background:var(--code); padding:12px; overflow:auto; border-radius:6px; }}
    .markdown-body code {{ background:rgba(175,184,193,.2); padding:.1em .3em; border-radius:6px; }}
    .markdown-body pre code {{ background:transparent; padding:0; }}
    .markdown-body table {{ border-collapse:collapse; }}
    .markdown-body th,.markdown-body td {{ border:1px solid var(--border); padding:6px 13px; }}
    .markdown-body blockquote {{ margin:0; padding:0 1em; color:var(--muted); border-left:.25em solid #d0d7de; }}
    .markdown-body img {{ max-width:100%; }}
    .meta {{ color:var(--muted); font-size:13px; margin-bottom:16px; }}
    @media (max-width: 900px) {{ .layout {{ flex-direction:column; }} nav {{ width:auto; border-right:0; border-bottom:1px solid var(--border); }} }}
  </style>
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
{mermaid_html}  <script>
    const es = new EventSource('/events');
    es.addEventListener('reload', () => window.location.reload());
  </script>
</body>
</html>"""


def render_empty(root_name: str) -> str:
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>MRKview</title></head>
<body style='font-family:system-ui;padding:24px'><h1>MRKview</h1><p>No markdown files found in {escape(root_name)}.</p></body></html>"""
