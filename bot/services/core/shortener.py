"""URL shortener client for the common `GET /api?api=KEY&url=LINK` JSON API."""
from __future__ import annotations

import logging

import aiohttp

log = logging.getLogger(__name__)


class Shortener:
    def __init__(self, site: str, api_key: str) -> None:
        self.site, self.api_key = site, api_key
        self._session: aiohttp.ClientSession | None = None

    @property
    def enabled(self) -> bool:
        return bool(self.site and self.api_key)

    async def close(self) -> None:
        if self._session:
            await self._session.close()

    async def shorten(self, url: str) -> str | None:
        """Short link, or None on any failure (callers decide what to do)."""
        if not self.enabled:
            return None
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))
        try:
            async with self._session.get(f"https://{self.site}/api",
                                         params={"api": self.api_key, "url": url}) as r:
                data = await r.json(content_type=None)
        except Exception as exc:  # never log the request URL: it holds the key
            log.warning("shortener request failed: %s", type(exc).__name__)
            return None
        if not isinstance(data, dict):
            return None
        link = data.get("shortenedUrl") or data.get("short_url") or data.get("shortlink")
        ok = str(data.get("status", "success")).lower() in ("success", "ok", "true")
        return link if ok and isinstance(link, str) and link.startswith("http") else None
