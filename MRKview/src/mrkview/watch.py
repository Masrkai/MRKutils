from __future__ import annotations

import asyncio
from pathlib import Path

from watchfiles import awatch


class ChangeBroker:
    def __init__(self) -> None:
        self.version = 0
        self._event = asyncio.Event()

    def bump(self) -> None:
        self.version += 1
        self._event.set()
        self._event = asyncio.Event()

    async def wait(self, last: int) -> int:
        while self.version == last:
            await self._event.wait()
        return self.version


async def watch_root(root: Path, broker: ChangeBroker, stop: asyncio.Event) -> None:
    async for _changes in awatch(root, stop_event=stop, recursive=True):
        broker.bump()
