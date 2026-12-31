"""One or more MongoDB databases. The first holds app data; files may span all."""
from __future__ import annotations

import asyncio
import logging
import time

from pymongo import AsyncMongoClient

from bot.database.dbselect import pick_index

log = logging.getLogger(__name__)
_STATS_TTL = 60.0


class DbPool:
    def __init__(self, uris: tuple[str, ...], name: str, cap_mb: int, margin_pct: int) -> None:
        self.cap_mb = cap_mb
        self.margin_pct = margin_pct
        self._clients = [AsyncMongoClient(uri, serverSelectionTimeoutMS=15_000) for uri in uris]
        self.dbs = [client[name] for client in self._clients]
        self._usage: list[tuple[float, int | None]] = [(float("-inf"), None)] * len(self.dbs)

    @property
    def primary(self):
        return self.dbs[0]

    async def start(self) -> None:
        for i, client in enumerate(self._clients):
            await client.admin.command("ping")
            log.info("MongoDB #%d reachable", i + 1)
        for db in self.dbs:
            await db.files.create_index("tokens")
            await db.files.create_index([("indexed_at", -1)])
            await db.files.create_index("title_norm")
        primary = self.primary
        await primary.scheduled_deletes.create_index("delete_at")
        await primary.users.create_index("banned")
        await primary.chats.create_index("status")
        await primary.requests.create_index([("status", 1), ("key", 1)])
        await primary.requests.create_index([("status", 1), ("tokens", 1)])
        await primary.requests.create_index("key")
        await primary.requests.create_index([("user_id", 1), ("key", 1), ("status", 1)])
        await primary.premium.create_index("expires_at")
        await primary.payments.create_index("user_id")
        for ttl_col in (primary.links, primary.posted, primary.tmdb_cache, primary.verify_tokens):
            await ttl_col.create_index("expires_at", expireAfterSeconds=0)

    async def used_bytes(self, i: int, *, force: bool = False) -> int | None:
        stamp, cached = self._usage[i]
        if not force and time.monotonic() - stamp < _STATS_TTL:
            return cached
        try:
            stats = await self.dbs[i].command("dbstats")
            used = int(stats.get("dataSize", 0)) + int(stats.get("indexSize", 0))
        except Exception as exc:  # stats are best effort
            log.warning("dbstats failed for DB #%d: %r", i + 1, exc)
            used = None
        self._usage[i] = (time.monotonic(), used)
        return used

    async def usage_report(self) -> list[tuple[int, int | None]]:
        return [(i, await self.used_bytes(i, force=True)) for i in range(len(self.dbs))]

    async def pick_files_db(self) -> int:
        usage = await asyncio.gather(*(self.used_bytes(i) for i in range(len(self.dbs))))
        return pick_index(usage, self.cap_mb, self.margin_pct)

    async def files_dbs(self) -> list[int]:
        """Every database with room, so writes can be shared (each has its own rate limit)."""
        usage = await asyncio.gather(*(self.used_bytes(i) for i in range(len(self.dbs))))
        limit = self.cap_mb * 1024 * 1024 * (100 - self.margin_pct) / 100
        return [i for i, used in enumerate(usage) if (used or 0) < limit] or [await self.pick_files_db()]

    async def close(self) -> None:
        for client in self._clients:
            await client.close()
