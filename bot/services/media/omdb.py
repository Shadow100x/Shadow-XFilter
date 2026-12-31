"""OMDb client: the IMDb rating for an IMDb id. Optional; failures mean "no data"."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

import aiohttp

log = logging.getLogger(__name__)


class Omdb:
    def __init__(self, api_key: str, cache_col=None) -> None:
        self.api_key, self.cache = api_key, cache_col
        self._session: aiohttp.ClientSession | None = None

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def close(self) -> None:
        if self._session:
            await self._session.close()

    async def rating(self, imdb_id: str) -> dict | None:
        if not (self.enabled and imdb_id):
            return None
        key = f"o|{imdb_id}"
        if self.cache is not None:
            row = await self.cache.find_one({"_id": key})
            if row:
                return row["data"]
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))
        try:
            async with self._session.get("https://www.omdbapi.com/",
                                         params={"i": imdb_id, "apikey": self.api_key}) as r:
                data = await r.json(content_type=None)
        except Exception as exc:  # the URL holds the key, so log only the type
            log.warning("OMDb request failed: %s", type(exc).__name__)
            return None
        if not isinstance(data, dict) or data.get("Response") != "True":
            return None
        clean = lambda v: None if v in (None, "N/A", "") else v
        info = {"rating": clean(data.get("imdbRating")), "votes": clean(data.get("imdbVotes")),
                "rated": clean(data.get("Rated")), "awards": clean(data.get("Awards"))}
        if self.cache is not None:
            await self.cache.update_one(
                {"_id": key}, {"$set": {"data": info, "expires_at": datetime.now(timezone.utc) + timedelta(days=7)}},
                upsert=True)
        return info
