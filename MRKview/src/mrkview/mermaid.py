from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Bump when the mmdc invocation or its output changes so cached diagrams are invalidated.
CACHE_VERSION = "v1"

_NAME_RE = re.compile(r"^mermaid-[0-9a-f]{16}\.svg$")


class MermaidError(Exception):
    pass


@dataclass(slots=True)
class MermaidRenderer:
    cache_dir: Path
    mmdc: str = "mmdc"
    timeout: int = 120

    def render(self, code: str) -> str:
        """Render a Mermaid block to a cached SVG and return its file name."""
        digest = hashlib.sha256((CACHE_VERSION + "\0" + code).encode("utf-8")).hexdigest()[:16]
        name = f"mermaid-{digest}.svg"
        target = self.cache_dir / name
        if target.is_file() and target.stat().st_size > 0:
            return name

        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise MermaidError(f"cannot create diagram cache {self.cache_dir}: {exc}") from exc
        with tempfile.TemporaryDirectory(dir=self.cache_dir, prefix=".render-") as tmp:
            tmp_dir = Path(tmp)
            source = tmp_dir / "diagram.mmd"
            output = tmp_dir / "diagram.svg"
            source.write_text(code, encoding="utf-8")

            cmd = [
                self.mmdc,
                "--input",
                str(source),
                "--output",
                str(output),
                "--theme",
                "dark",
                "--backgroundColor",
                "transparent",
            ]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout)
            except FileNotFoundError as exc:
                raise MermaidError(f"mmdc not found: {self.mmdc}") from exc
            except subprocess.TimeoutExpired as exc:
                raise MermaidError(f"mmdc timed out after {self.timeout}s") from exc

            if proc.returncode != 0 or not output.is_file() or output.stat().st_size == 0:
                detail = (proc.stderr or proc.stdout or "").strip().splitlines()
                message = detail[-1] if detail else f"mmdc exited with {proc.returncode}"
                raise MermaidError(f"mmdc failed for diagram {digest}: {message}")

            try:
                os.replace(output, target)
            except OSError as exc:
                raise MermaidError(f"cannot write diagram cache {target}: {exc}") from exc

        return name

    def resolve(self, name: str) -> Path | None:
        """Return a cached SVG path for a safe diagram file name, else None."""
        if not _NAME_RE.match(name):
            return None
        path = self.cache_dir / name
        return path if path.is_file() else None
