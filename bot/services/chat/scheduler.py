"""Persistent auto-delete: jobs live in the database, one sweeper deletes them.

Unlike per-message sleep tasks, pending deletions survive restarts and cost
one cheap query every few seconds instead of one coroutine per message.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Awaitable, Callable, Iterable, Protocol

log = logging.getLogger(__name__)
_TELEGRAM_DELETE_LIMIT = 100


class ScheduleStore(Protocol):
    async def add(self, chat_id: int, message_ids: list[int], delete_at: float) -> None: ...
    async def fetch_due(self, now: float, limit: int) -> list[dict]: ...
    async def remove(self, job_ids: list) -> None: ...


def _chunks(items: list[int], size: int) -> Iterable[list[int]]:
    for i in range(0, len(items), size):
        yield items[i:i + size]


class DeleteScheduler:
    def __init__(self, store: ScheduleStore,
                 deleter: Callable[[int, list[int]], Awaitable[object]],
                 *, interval: float = 5.0, batch: int = 200,
                 clock: Callable[[], float] = time.time) -> None:
        self.store = store
        self.deleter = deleter
        self.interval = interval
        self.batch = batch
        self._clock = clock
        self.backoff = 0.0

    async def schedule(self, chat_id: int, message_ids: Iterable[int | None],
                       delay: float) -> None:
        ids = [int(i) for i in message_ids if i]
        if delay <= 0 or not ids:
            return
        await self.store.add(chat_id, ids, self._clock() + delay)

    async def sweep(self) -> int:
        """Delete everything that is due; return how many jobs were finished."""
        due = await self.store.fetch_due(self._clock(), self.batch)
        finished: list = []
        for job in due:
            try:
                for chunk in _chunks(list(job["message_ids"]), _TELEGRAM_DELETE_LIMIT):
                    await self.deleter(job["chat_id"], chunk)
            except Exception as exc:
                if type(exc).__name__ == "FloodWait":
                    self.backoff = float(getattr(exc, "value", 5)) + 1
                    log.warning("FloodWait while deleting; pausing %.0fs", self.backoff)
                    break  # keep this job and the rest for the next sweep
                log.debug("dropping delete job %s: %r", job.get("_id"), exc)
            finished.append(job["_id"])
        if finished:
            await self.store.remove(finished)
        return len(finished)

    async def run(self) -> None:
        while True:
            try:
                await self.sweep()
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("delete sweep failed")
            pause = max(self.interval, self.backoff)
            self.backoff = 0.0
            await asyncio.sleep(pause)
