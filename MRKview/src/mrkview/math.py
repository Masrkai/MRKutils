from __future__ import annotations

import asyncio
import hashlib
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Bump when the pandoc invocation or its output changes to invalidate cached math.
CACHE_VERSION = "v2"

_MATH_RE = re.compile(r"<math\b[^>]*>.*?</math>", re.DOTALL)


class MathError(Exception):
    pass


@dataclass(slots=True)
class _ProcResult:
    returncode: int
    stdout: str
    stderr: str


@dataclass(slots=True)
class MathRenderer:
    cache_dir: Path
    pandoc: str = "pandoc"
    timeout: int = 60

    async def render(self, expression: str, *, display: bool) -> str:
        """Convert LaTeX math to a MathML fragment with pandoc and return it from the cache."""
        mode = "display" if display else "inline"
        digest = hashlib.sha256(
            (CACHE_VERSION + "\0" + mode + "\0" + expression).encode("utf-8")
        ).hexdigest()[:16]
        target = self.cache_dir / f"math-{digest}.mathml"
        if target.is_file():
            try:
                return target.read_text(encoding="utf-8")
            except OSError as exc:
                raise MathError(f"cannot read math cache {target}: {exc}") from exc

        fragment = await self._convert(expression, display=display)
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise MathError(f"cannot create math cache {self.cache_dir}: {exc}") from exc

        with tempfile.TemporaryDirectory(dir=self.cache_dir, prefix=".render-") as tmp:
            staged = Path(tmp) / "math.mathml"
            staged.write_text(fragment, encoding="utf-8")
            try:
                os.replace(staged, target)
            except OSError as exc:
                raise MathError(f"cannot write math cache {target}: {exc}") from exc

        return fragment

    async def _run_subprocess(self, cmd: list[str], input_text: str | None = None) -> _ProcResult:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE if input_text is not None else None,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_data, stderr_data = await proc.communicate(
            input=input_text.encode("utf-8") if input_text is not None else None
        )
        return _ProcResult(
            returncode=proc.returncode or 0,
            stdout=stdout_data.decode("utf-8", errors="replace"),
            stderr=stderr_data.decode("utf-8", errors="replace"),
        )

    async def _convert(self, expression: str, *, display: bool) -> str:
        """Use pandoc's LaTeX reader and HTML writer to produce a MathML fragment.

        The output keeps the original TeX in a MathML <annotation>, so the math is
        real text in the DOM (selectable, copyable, and scalable) with no client-side
        math library. Pandoc is also the math reader used by MRKcompile, so both tools
        start from the same LaTeX parsing rules.
        """
        source = (f"\\[{expression}\\]" if display else f"\\({expression}\\)")
        cmd = [
            self.pandoc,
            "-f",
            "latex",
            "-t",
            "html",
            "--mathml",
            "--wrap=none",
        ]
        try:
            proc = await asyncio.wait_for(
                self._run_subprocess(cmd, input_text=source),
                timeout=float(self.timeout),
            )
        except FileNotFoundError as exc:
            raise MathError(f"pandoc not found: {self.pandoc}") from exc
        except asyncio.TimeoutError as exc:
            raise MathError(f"pandoc timed out after {self.timeout}s") from exc

        match = _MATH_RE.search(proc.stdout)
        if proc.returncode != 0 or match is None:
            detail = (proc.stderr or "").strip().splitlines()
            message = detail[-1] if detail else f"pandoc exited with {proc.returncode}"
            raise MathError(f"pandoc could not convert math {expression!r}: {message}")
        return match.group(0)
