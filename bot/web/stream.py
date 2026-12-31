"""Watch / stream / download endpoints backed by Telegram (signed, expiring links)."""
from __future__ import annotations

import html
import logging
import mimetypes
from collections import OrderedDict
from urllib.parse import quote

from aiohttp import web

from bot.Script import script
from bot.services.media.streamlink import parse_range, verify_token

log = logging.getLogger(__name__)
_CHUNK = 1024 * 1024        # Telegram's download chunk size


class StreamService:
    def __init__(self, ctx, client, helpers=()) -> None:
        self.ctx = ctx
        self.clients = [client, *helpers]           # index 0 is the main bot
        self.load = [0] * len(self.clients)         # running streams per bot
        self._messages: OrderedDict[tuple[int, int, int], object] = OrderedDict()

    def routes(self) -> list[web.RouteDef]:
        return [web.get("/watch/{token}", self.watch),
                web.get("/stream/{token}", self.stream),
                web.get("/download/{token}", self.download)]

    def _pick(self) -> int:
        return min(range(len(self.clients)), key=self.load.__getitem__)

    async def _lookup(self, request) -> tuple[dict, str]:
        uid = verify_token(self.ctx.cfg.bot_token, request.match_info["token"])
        if uid is None:
            raise web.HTTPForbidden(text=script.WEB_BAD_LINK)
        doc = await self.ctx.files.get(uid)
        if doc is None:
            raise web.HTTPNotFound(text=script.WEB_NOT_FOUND)
        return doc, request.match_info["token"]

    async def _message(self, index: int, doc: dict):
        """The source post as seen by bot `index` (file references differ per bot)."""
        key = (index, doc["chat_id"], doc["message_id"])
        msg = self._messages.get(key)
        if msg is None:
            msg = await self.clients[index].get_messages(doc["chat_id"], doc["message_id"])
            if getattr(msg, "empty", False) or not (msg.video or msg.document or msg.audio):
                raise web.HTTPNotFound(text=script.WEB_SOURCE_GONE)
            self._messages[key] = msg
            while len(self._messages) > 200:
                self._messages.popitem(last=False)
        return msg

    async def watch(self, request: web.Request) -> web.Response:
        if not self.ctx.flags.stream:
            raise web.HTTPNotFound()
        doc, token = await self._lookup(request)
        name = html.escape(doc["file_name"])
        download = (f'<p><a href="/download/{token}">{script.WEB_DOWNLOAD}</a></p>'
                    if self.ctx.flags.download else "")
        page = f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{name}</title>
<style>body{{margin:0;background:#111;color:#eee;font:16px system-ui;text-align:center}}
video{{width:100%;max-height:80vh;background:#000}}h1{{font-size:1rem;padding:.6rem;word-break:break-all}}
a{{color:#6cf}}</style></head><body><h1>{name}</h1>
<video controls autoplay playsinline preload="metadata" src="/stream/{token}"></video>{download}
<p style="font-size:.8rem;opacity:.7">{script.WEB_HINT}</p>
</body></html>"""
        return web.Response(text=page, content_type="text/html")

    async def stream(self, request: web.Request) -> web.StreamResponse:
        if not self.ctx.flags.stream:
            raise web.HTTPNotFound()
        return await self._serve(request, attachment=False)

    async def download(self, request: web.Request) -> web.StreamResponse:
        if not self.ctx.flags.download:
            raise web.HTTPNotFound()
        return await self._serve(request, attachment=True)

    async def _serve(self, request: web.Request, attachment: bool) -> web.StreamResponse:
        doc, _ = await self._lookup(request)
        index = self._pick()
        try:
            msg = await self._message(index, doc)
        except Exception as exc:  # e.g. a helper bot isn't in that channel
            if index == 0:
                raise
            log.warning("helper bot %d could not read the file (%r); using the main bot", index, exc)
            index = 0
            msg = await self._message(index, doc)
        media = msg.video or msg.document or msg.audio
        size = int(media.file_size or doc["file_size"] or 0)
        if size <= 0:
            raise web.HTTPNotFound(text=script.WEB_EMPTY)
        span = parse_range(request.headers.get("Range"), size)
        if span == "invalid":
            raise web.HTTPRequestRangeNotSatisfiable(headers={"Content-Range": f"bytes */{size}"})
        start, end = span if span else (0, size - 1)
        if sum(self.load) >= self.ctx.cfg.stream_max_concurrent * len(self.clients):
            raise web.HTTPServiceUnavailable(text=script.WEB_BUSY,
                                             headers={"Retry-After": "10"})
        name = doc["file_name"]
        headers = {
            "Content-Type": doc.get("mime_type") or mimetypes.guess_type(name)[0] or "application/octet-stream",
            "Content-Length": str(end - start + 1),
            "Accept-Ranges": "bytes",
            "Content-Disposition": ("attachment" if attachment else "inline")
                                   + f"; filename*=UTF-8''{quote(name)}",
        }
        if span:
            headers["Content-Range"] = f"bytes {start}-{end}/{size}"
        resp = web.StreamResponse(status=206 if span else 200, headers=headers)
        await resp.prepare(request)
        if request.method == "HEAD":
            return resp
        first, skip, remaining = start // _CHUNK, start % _CHUNK, end - start + 1
        chunks = (end // _CHUNK) - first + 1
        self.load[index] += 1
        try:
            async for chunk in self.clients[index].stream_media(msg, limit=chunks, offset=first):
                if skip:
                    chunk, skip = chunk[skip:], 0
                chunk = chunk[:remaining]
                await resp.write(chunk)
                remaining -= len(chunk)
                if remaining <= 0:
                    break
        except (ConnectionResetError, ConnectionError):
            pass                                      # the player closed the connection
        except Exception:
            log.exception("stream failed for %s", name)
        finally:
            self.load[index] -= 1
        return resp
