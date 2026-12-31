"""Telegraph pages for long text (used by /imdb when IMDB_PLOT_MODE=telegraph)."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone

import aiohttp

log = logging.getLogger(__name__)
_API = "https://api.telegra.ph"


class Telegraph:
    def __init__(self, settings_col, cache_col) -> None:
        self.settings, self.cache = settings_col, cache_col
        self._session: aiohttp.ClientSession | None = None
        self._token: str | None = None

    async def close(self) -> None:
        if self._session:
            await self._session.close()

    async def _post(self, method: str, **data) -> dict | None:
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))
        try:
            async with self._session.post(f"{_API}/{method}", data=data) as r:
                body = await r.json(content_type=None)
        except Exception as exc:
            log.warning("Telegraph %s failed: %s", method, type(exc).__name__)
            return None
        return body.get("result") if isinstance(body, dict) and body.get("ok") else None

    async def _account(self) -> str | None:
        if self._token:
            return self._token
        row = await self.settings.find_one({"_id": "telegraph"})
        if row:
            self._token = row["token"]
            return self._token
        result = await self._post("createAccount", short_name="Shadow XFilter", author_name="Shadow XFilter")
        if not result:
            return None
        self._token = result["access_token"]
        await self.settings.update_one({"_id": "telegraph"}, {"$set": {"token": self._token}}, upsert=True)
        return self._token

    async def page(self, cache_key: str, title: str, nodes: list[dict]) -> str | None:
        """URL of a page with these nodes; created once, then cached for 90 days."""
        row = await self.cache.find_one({"_id": f"tp|{cache_key}"})
        if row and row.get("data"):
            return row["data"]
        token = await self._account()
        if not token:
            return None
        result = await self._post("createPage", access_token=token, title=title[:256],
                                  content=json.dumps(nodes), return_content="false")
        if not result:
            return None
        await self.cache.update_one(
            {"_id": f"tp|{cache_key}"},
            {"$set": {"data": result["url"], "expires_at": datetime.now(timezone.utc) + timedelta(days=90)}},
            upsert=True)
        return result["url"]
