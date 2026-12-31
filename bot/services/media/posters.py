"""Decides which image a post uses: admin override > TMDB > default poster."""
from __future__ import annotations

import asyncio
import io
import logging

import aiohttp

log = logging.getLogger(__name__)
_SIZE = (2560, 1440)          # the previous bot's landscape size
_MAX_DOWNLOAD = 15 * 1024 * 1024


def to_landscape(data: bytes) -> bytes:
    """A 16:9 JPEG. Wide art is resized; a tall poster sits on a blurred copy of itself."""
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps

    img = Image.open(io.BytesIO(data)).convert("RGB")
    if img.width > img.height:
        out = img.resize(_SIZE, Image.LANCZOS)
    else:
        small = ImageOps.fit(img, (640, 360), Image.LANCZOS)
        back = small.filter(ImageFilter.GaussianBlur(14)).resize(_SIZE, Image.BILINEAR)
        out = ImageEnhance.Brightness(back).enhance(0.55)
        front = img.resize((round(img.width * _SIZE[1] / img.height), _SIZE[1]), Image.LANCZOS)
        out.paste(front, ((_SIZE[0] - front.width) // 2, 0))
    buf = io.BytesIO()
    out.save(buf, format="JPEG", quality=88)
    return buf.getvalue()


class Posters:
    def __init__(self, repo, default_url: str, landscape: bool, tmdb=None) -> None:
        self.repo = repo
        self.default_url = default_url
        self.landscape = landscape
        self.tmdb = tmdb
        self._made: dict[str, bytes] = {}      # a few recent posters, reused across chats

    async def prepare(self, photo):
        """What to hand to send_photo: image links become landscape files when enabled."""
        if not (self.landscape and isinstance(photo, str) and photo.startswith("http")):
            return photo                       # an admin's Telegram photo is left as it is
        data = self._made.get(photo)
        if data is None:
            try:
                timeout = aiohttp.ClientTimeout(total=12)
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.get(photo) as response:
                        response.raise_for_status()
                        raw = await response.content.read(_MAX_DOWNLOAD + 1)
                        while len(raw) <= _MAX_DOWNLOAD and not response.content.at_eof():
                            raw += await response.content.read(_MAX_DOWNLOAD + 1 - len(raw))
                if len(raw) > _MAX_DOWNLOAD:
                    return photo
                data = await asyncio.to_thread(to_landscape, raw)
            except Exception as exc:           # keep the original picture
                log.info("could not prepare poster: %r", exc)
                return photo
            if len(self._made) >= 8:
                self._made.pop(next(iter(self._made)))
            self._made[photo] = data
        out = io.BytesIO(data)
        out.name = "poster.jpg"
        return out

    async def for_title(self, title: str, title_norm: str, year: int | None,
                        is_series: bool) -> tuple[str | None, dict | None]:
        """(image, TMDB metadata) for a title, honouring admin overrides."""
        override = await self.repo.get(title_norm, year)
        pinned = (override["tmdb_id"], override["kind"]) if override and override.get("tmdb_id") else None
        meta = await self.tmdb.find(title, year, is_series, pinned) if self.tmdb else None
        return await self.resolve(title_norm, year, meta, override), meta

    async def resolve(self, title_norm: str, year: int | None, meta: dict | None,
                      override: dict | None = None) -> str | None:
        """Return a Telegram file_id or an image URL, or None for a text-only post."""
        if override is None:
            override = await self.repo.get(title_norm, year)
        if override and override.get("photo_id"):
            return override["photo_id"]
        if meta and not (override and override.get("blocked")):
            # landscape backdrop first; the portrait poster only when TMDB has none
            url = (meta.get("backdrop") or meta.get("poster")) if self.landscape else meta.get("poster")
            if url:
                return url
        return await self.repo.default_poster() or self.default_url or None
