from __future__ import annotations

from pathlib import Path

from .config import ServeConfig

MD_EXTS = {".md", ".markdown"}
DENY_SUFFIXES = {".exe", ".dll", ".so", ".dylib", ".py", ".sh", ".ps1", ".bat", ".cmd"}


class SiteError(Exception):
    pass


class NotFound(SiteError):
    pass


class Forbidden(SiteError):
    pass


def _normalize_rel(raw: str) -> str:
    raw = raw.replace("\\", "/").lstrip("/")
    parts: list[str] = []
    for part in raw.split("/"):
        if not part or part == ".":
            continue
        if part == "..":
            if not parts:
                raise Forbidden("path traversal is not allowed")
            parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)


def resolve_within_root(root: Path, raw: str) -> Path:
    rel = _normalize_rel(raw)
    candidate = (root / rel).resolve() if rel else root.resolve()
    root_resolved = root.resolve()
    try:
        candidate.relative_to(root_resolved)
    except ValueError as exc:
        raise Forbidden("path escapes root") from exc
    return candidate


def list_markdown_docs(config: ServeConfig) -> list[str]:
    root = config.root_dir
    docs: list[str] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in MD_EXTS:
            continue
        rel = p.relative_to(root).as_posix()
        # skip hidden/cache/build dirs
        parts = rel.split("/")
        if any(part.startswith(".") or part in {"node_modules", "__pycache__", "PDF", "resolved"} for part in parts[:-1]):
            continue
        docs.append(rel)
    docs.sort(key=lambda rel: (Path(rel).name.casefold(), rel))
    return docs


def choose_default_doc(config: ServeConfig, docs: list[str]) -> str | None:
    if config.default_doc and config.default_doc in docs:
        return config.default_doc
    if config.default_doc and (config.root_dir / config.default_doc).exists():
        return config.default_doc
    for name in ("README.md", "readme.md", "index.md"):
        if name in docs:
            return name
    return docs[0] if docs else None


def read_markdown(config: ServeConfig, raw: str) -> tuple[str, str]:
    rel = _normalize_rel(raw)
    path = resolve_within_root(config.root_dir, rel)
    if not path.exists() or not path.is_file():
        raise NotFound(f"not found: {rel}")
    if path.suffix.lower() not in MD_EXTS:
        raise NotFound(f"not a markdown file: {rel}")
    return rel, path.read_text(encoding="utf-8")


def resolve_asset(config: ServeConfig, raw: str) -> Path:
    rel = _normalize_rel(raw)
    path = resolve_within_root(config.root_dir, rel)
    if not path.exists() or not path.is_file():
        raise NotFound(f"not found: {rel}")
    # deny hidden segments and obvious executable/script assets
    if any(part.startswith(".") for part in Path(rel).parts):
        raise Forbidden("hidden asset not allowed")
    if path.suffix.lower() in DENY_SUFFIXES:
        raise Forbidden("asset type not allowed")
    return path
