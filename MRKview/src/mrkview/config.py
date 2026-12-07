from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class ServeConfig:
    target: Path
    root_dir: Path
    default_doc: str | None
    mode: str  # "file" or "dir"

    @property
    def watch_root(self) -> Path:
        return self.root_dir


def build_config(target: str | Path) -> ServeConfig:
    p = Path(target).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"target not found: {p}")
    if p.is_file():
        if p.suffix.lower() not in {".md", ".markdown"}:
            raise ValueError(f"not a markdown file: {p}")
        return ServeConfig(target=p, root_dir=p.parent, default_doc=p.name, mode="file")
    if p.is_dir():
        return ServeConfig(target=p, root_dir=p, default_doc=None, mode="dir")
    raise ValueError(f"unsupported target: {p}")
