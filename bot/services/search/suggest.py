"""'Did you mean' suggestions built from titles that really are in the index."""
from __future__ import annotations

import asyncio
import difflib
import time
from typing import Awaitable, Callable

from bot.services.search.text import normalize


def best_matches(query: str, norms: list[str], titles: list[str],
                 limit: int = 5, cutoff: int = 72) -> list[str]:
    if not query or not norms:
        return []
    try:
        from rapidfuzz import fuzz, process
    except ImportError:  # slower stdlib fallback
        lookup = dict(zip(norms, titles))
        found = difflib.get_close_matches(query, norms, n=limit, cutoff=cutoff / 100)
        return [lookup[n] for n in found]
    hits = process.extract(query, norms, scorer=fuzz.WRatio, limit=limit * 2,
                           score_cutoff=cutoff)
    out: list[str] = []
    for _, _, idx in hits:
        if titles[idx] not in out:
            out.append(titles[idx])
        if len(out) == limit:
            break
    return out


class TitleIndex:
    """Lazily loaded, periodically refreshed list of (normalised, display) titles."""

    def __init__(self, loader: Callable[[], Awaitable[list[tuple[str, str]]]],
                 ttl: float = 600.0, clock: Callable[[], float] = time.monotonic) -> None:
        self._loader = loader
        self._ttl = ttl
        self._clock = clock
        self._norms: list[str] = []
        self._titles: list[str] = []
        self._loaded_at: float | None = None
        self._lock = asyncio.Lock()

    def _fresh(self) -> bool:
        return self._loaded_at is not None and self._clock() - self._loaded_at < self._ttl

    async def _ensure(self) -> None:
        if self._fresh():
            return
        async with self._lock:
            if self._fresh():
                return
            rows = await self._loader()
            self._norms = [n for n, _ in rows]
            self._titles = [t for _, t in rows]
            self._loaded_at = self._clock()

    async def suggest(self, query: str, limit: int = 5, cutoff: int = 72) -> list[str]:
        await self._ensure()
        return await asyncio.get_running_loop().run_in_executor(
            None, best_matches, normalize(query), self._norms, self._titles, limit, cutoff)
