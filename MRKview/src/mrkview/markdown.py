from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from html import escape, unescape

import cmarkgfm
import yaml
from cmarkgfm.cmark import Options

from .mermaid import MermaidError, MermaidRenderer

OPTS = Options.CMARK_OPT_GITHUB_PRE_LANG | Options.CMARK_OPT_SMART | Options.CMARK_OPT_UNSAFE
FM_RE = re.compile(r"\A---[ \t]*\r?\n(?P<body>.*?)(?:\r?\n)(?:---|\.\.\.)[ \t]*(?:\r?\n|$)", re.DOTALL)
HEADING_RE = re.compile(r"<h(?P<lvl>[1-6])(?P<attrs>[^>]*)>(?P<inner>.*?)</h(?P=lvl)>", re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")
PRE_CODE_RE = re.compile(r'<pre(?P<attrs>[^>]*)><code(?P<cattrs>[^>]*)>(?P<code>.*?)</code></pre>', re.DOTALL)
LANG_RE = re.compile(r'\blang="([^"]+)"|\blanguage-([A-Za-z0-9_-]+)"')
ATTR_RE = re.compile(r'''(?P<attr>(?:src|href))=(?P<q>["'])(?P<val>.*?)(?P=q)''')


@dataclass(slots=True)
class FrontMatter:
    title: str | None = None
    raw: dict = field(default_factory=dict)


@dataclass(slots=True)
class MarkdownPage:
    body: str
    frontmatter: FrontMatter
    html: str
    title: str


def parse_frontmatter(text: str) -> tuple[FrontMatter, str]:
    m = FM_RE.match(text)
    if not m:
        return FrontMatter(), text
    raw: dict = {}
    try:
        loaded = yaml.safe_load(m.group("body"))
        if isinstance(loaded, dict):
            raw = {str(k): v for k, v in loaded.items()}
    except yaml.YAMLError:
        raw = {}
    title = raw.get("title") if isinstance(raw.get("title"), str) and raw.get("title").strip() else None
    return FrontMatter(title=title, raw=raw), text[m.end():]


def _slug(text: str) -> str:
    s = unescape(TAG_RE.sub("", text)).strip().lower()
    s = re.sub(r"[^a-z0-9\s_-]", "", s)
    s = re.sub(r"[\s_]+", "-", s).strip("-")
    return s or "section"


def _add_ids(html: str) -> str:
    seen: dict[str, int] = {}

    def repl(m: re.Match[str]) -> str:
        lvl = m.group("lvl")
        attrs = m.group("attrs")
        inner = m.group("inner")
        if re.search(r'\bid="', attrs):
            return m.group(0)
        base = _slug(inner)
        n = seen.get(base, 0)
        seen[base] = n + 1
        ident = base if n == 0 else f"{base}-{n}"
        return f'<h{lvl}{attrs} id="{escape(ident, quote=True)}">{inner}</h{lvl}>'

    return HEADING_RE.sub(repl, html)


def _rewrite_mermaid(html: str, mermaid: MermaidRenderer | None) -> str:
    if mermaid is None:
        return html

    def repl(m: re.Match[str]) -> str:
        attrs = m.group("attrs") + " " + m.group("cattrs")
        lang_m = LANG_RE.search(attrs)
        lang = (lang_m.group(1) or lang_m.group(2) or "").lower() if lang_m else ""
        if lang != "mermaid":
            return m.group(0)
        code = unescape(m.group("code"))
        try:
            name = mermaid.render(code)
        except MermaidError as exc:
            print(f"warning: {exc}", file=sys.stderr)
            message = escape(str(exc))
            return f'<div class="mermaid-error" role="alert">Mermaid render failed: {message}</div>'
        return (
            f'<figure class="mermaid"><img src="/diagram/{escape(name, quote=True)}"'
            ' alt="Mermaid diagram" loading="lazy" /></figure>'
        )

    return PRE_CODE_RE.sub(repl, html)


def _is_relative_url(url: str) -> bool:
    u = url.strip()
    if not u:
        return False
    lower = u.lower()
    if lower.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
        return False
    return True


def _resolve_doc_relative(current_rel: str, target: str) -> str:
    # current_rel is a root-relative file path like "book/chapters/01-intro.md"
    base_dir = "/".join(current_rel.replace("\\", "/").split("/")[:-1])
    combined = f"{base_dir}/{target}" if base_dir else target
    parts: list[str] = []
    for part in combined.replace("\\", "/").split("/"):
        if not part or part == ".":
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)


def _rewrite_relative_urls(html: str, current_rel: str) -> str:
    def repl(m: re.Match[str]) -> str:
        attr = m.group("attr")
        q = m.group("q")
        val = m.group("val")
        if not _is_relative_url(val):
            return m.group(0)
        # split anchor/query
        url = val
        suffix = ""
        for sep in ("#", "?"):
            if sep in url:
                i = url.find(sep)
                url, suffix = url[:i], url[i:] + suffix
        resolved = _resolve_doc_relative(current_rel, url)
        if not resolved:
            return m.group(0)
        lower = resolved.lower()
        if lower.endswith(".md") or lower.endswith(".markdown"):
            new = f"/view/{escape(resolved, quote=True)}{escape(suffix, quote=True)}"
        else:
            new = f"/asset/{escape(resolved, quote=True)}{escape(suffix, quote=True)}"
        # For href to markdown keep as view; for src use asset
        if attr == "href" and not (lower.endswith(".md") or lower.endswith(".markdown")):
            new = f"/asset/{escape(resolved, quote=True)}{escape(suffix, quote=True)}"
        return f"{attr}={q}{new}{q}"

    return ATTR_RE.sub(repl, html)


def render_markdown(
    text: str,
    *,
    fallback_title: str,
    current_rel: str = "",
    mermaid: MermaidRenderer | None = None,
) -> MarkdownPage:
    fm, body = parse_frontmatter(text)
    html = cmarkgfm.github_flavored_markdown_to_html(body, options=OPTS)
    html = _add_ids(html)
    if current_rel:
        html = _rewrite_relative_urls(html, current_rel)
    html = _rewrite_mermaid(html, mermaid)
    title = fm.title or fallback_title
    return MarkdownPage(body=body, frontmatter=fm, html=html, title=title)
