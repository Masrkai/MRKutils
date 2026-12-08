from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _default_cache_dir() -> Path:
    override = os.environ.get("MRKVIEW_CACHE_DIR")
    if override:
        return Path(override).expanduser()
    base = os.environ.get("XDG_CACHE_HOME")
    root = Path(base).expanduser() if base else Path.home() / ".cache"
    return root / "mrkview" / "diagrams"


@dataclass(slots=True)
class ServeConfig:
    target: Path
    root_dir: Path
    default_doc: str | None
    mode: str  # "file" or "dir"
    cache_dir: Path
    mmdc: str = "mmdc"
    mermaid_timeout: int = 120

    @property
    def watch_root(self) -> Path:
        return self.root_dir


def build_config(
    target: str | Path,
    *,
    cache_dir: str | Path | None = None,
    mmdc: str | None = None,
    mermaid_timeout: int | None = None,
) -> ServeConfig:
    p = Path(target).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"target not found: {p}")
    cache = Path(cache_dir).expanduser() if cache_dir is not None else _default_cache_dir()
    mmdc_bin = mmdc or os.environ.get("MMDC") or "mmdc"
    if mermaid_timeout is not None:
        timeout = mermaid_timeout
    else:
        timeout = int(os.environ.get("MRKVIEW_MMDC_TIMEOUT", "120"))
    if p.is_file():
        if p.suffix.lower() not in {".md", ".markdown"}:
            raise ValueError(f"not a markdown file: {p}")
        return ServeConfig(
            target=p,
            root_dir=p.parent,
            default_doc=p.name,
            mode="file",
            cache_dir=cache,
            mmdc=mmdc_bin,
            mermaid_timeout=timeout,
        )
    if p.is_dir():
        return ServeConfig(
            target=p,
            root_dir=p,
            default_doc=None,
            mode="dir",
            cache_dir=cache,
            mmdc=mmdc_bin,
            mermaid_timeout=timeout,
        )
    raise ValueError(f"unsupported target: {p}")
