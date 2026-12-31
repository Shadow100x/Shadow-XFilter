"""Top 10 lists: scheduled daily/weekly/monthly digests and on-demand /top, /topseries."""
from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from pyrogram import enums, filters
from pyrogram.types import LinkPreviewOptions

from bot.context import AppContext
from bot.handlers.user.releases import release_post
from bot.services.media.digest import PERIOD_LABEL, WINDOW_DAYS, due_periods
from bot.services.chat.format import start_link
from bot.services.media.posttext import build_list
from bot.services.search.query import parse_query
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
_ALIASES = {"day": "daily", "daily": "daily", "week": "weekly", "weekly": "weekly",
            "month": "monthly", "monthly": "monthly"}


class TopLists:
    """Builds and sends Top 10 messages; shared by digests and commands."""

    def __init__(self, ctx: AppContext, client) -> None:
        self.ctx, self.client = ctx, client
        self._cache: dict[tuple[bool, str], tuple[float, list[dict]]] = {}

    async def entries(self, series: bool, kind: str, fresh: bool = False) -> list[dict]:
        key = (series, kind)
        cached = self._cache.get(key)
        if cached and not fresh and time.monotonic() - cached[0] < 300:
            return cached[1]
        since = datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS[kind])
        rows = await self.ctx.files.top_titles(since, series, 10)
        self._cache[key] = (time.monotonic(), rows)
        return rows

    async def latest(self, series: bool) -> list[dict]:
        key = (series, "latest")
        cached = self._cache.get(key)
        if cached and time.monotonic() - cached[0] < 60:
            return cached[1]
        rows = await self.ctx.files.latest_titles(series, 10)
        self._cache[key] = (time.monotonic(), rows)
        return rows

    async def build(self, rows: list[dict], series: bool, kind: str, with_poster: bool,
                    latest: bool = False):
        """Return (text, photo-or-None): every title in the text is a link to its files."""
        ctx = self.ctx
        photo = None
        if with_poster and rows:
            for row in rows[:4]:             # the first of the top titles with a wide image
                image, meta = await ctx.posters.for_title(row["title"], row["title_norm"],
                                                          row["year"], series)
                photo = photo or image
                if meta and meta.get("backdrop"):
                    photo = image
                    break
        label = script.KIND_SERIES if series else script.KIND_MOVIES
        head = (script.LATEST_HEADER.format(kind=label) if latest else
                script.TOP_N_HEADER.format(count=len(rows), kind=label, period=PERIOD_LABEL.get(kind, "")))
        entries = []
        for row in rows:
            link_id = await ctx.links.create(parse_query(row["title"]), row["title"])
            entries.append({**row, "url": start_link(ctx.bot_username, "s", link_id)})
        return build_list(head, entries, max_len=1000 if photo else 3900), photo

    async def send(self, chat_id: int, built) -> object | None:
        text, photo = built
        sender = self.ctx.sender
        if photo:
            try:
                return await sender.call(chat_id, self.client.send_photo, chat_id,
                                         await self.ctx.posters.prepare(photo),
                                         caption=text, parse_mode=_HTML)
            except Exception as exc:  # unusable image: send text instead
                log.info("Top 10 photo failed (%r); sending text", exc)
        return await sender.call(chat_id, self.client.send_message, chat_id, text,
                                 parse_mode=_HTML, link_preview_options=_NO_PREVIEW)


class DigestPoster:
    """Posts each group's chosen digest once per period (day / ISO week / month)."""

    def __init__(self, ctx: AppContext, lists: TopLists) -> None:
        self.ctx, self.lists = ctx, lists
        self._tz = ZoneInfo(ctx.cfg.timezone)
        self._done: set[tuple[str, str]] = set()

    async def run(self) -> None:
        while True:
            await asyncio.sleep(60)
            try:
                await self.tick()
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("digest tick failed")

    async def tick(self) -> None:
        cfg = self.ctx.cfg
        now = datetime.now(self._tz)
        for kind, key in due_periods(now, cfg.digest_hour, cfg.digest_weekday, cfg.digest_month_day):
            if (kind, key) in self._done:
                continue
            await self._send_kind(kind, key)
            self._done.add((kind, key))
        if len(self._done) > 20:
            self._done = set(sorted(self._done, key=lambda x: x[1])[-10:])

    async def _send_kind(self, kind: str, key: str) -> None:
        await self._post(kind, key, "digest", latest=False)
        await self._post(kind, key, "latest_digest", latest=True)
        await self._releases(kind, key)

    async def _releases(self, kind: str, key: str) -> None:
        """New movies and series from TMDB, for groups that chose this period."""
        ctx = self.ctx
        targets = [c for c in list(ctx.approved)
                   if (await ctx.chats.settings(c))["release_digest"] == kind]
        if not targets:
            return
        posts = [p for p in [await release_post(ctx, k, WINDOW_DAYS[kind]) for k in ("movie", "tv")] if p]
        if not posts:
            return
        for chat_id in targets:
            if not await ctx.chats.digest_claim(chat_id, f"release_{kind}", key):
                continue
            for text in posts:
                try:
                    await ctx.sender.call(chat_id, self.lists.client.send_message, chat_id, text,
                                          parse_mode=_HTML, link_preview_options=_NO_PREVIEW)
                except Exception as exc:
                    log.warning("release post to %s failed: %r", chat_id, exc)
                    break

    async def _post(self, kind: str, key: str, setting: str, latest: bool) -> None:
        """Send the Top 10 (or latest uploads) list to every group that chose this period."""
        ctx = self.ctx
        targets = []
        for chat_id in list(ctx.approved):
            settings = await ctx.chats.settings(chat_id)
            if settings[setting] == kind:
                targets.append((chat_id, settings["top_poster"]))
        if not targets:
            return
        lists = {}
        for series in (False, True):
            rows = await self.lists.entries(series, kind, fresh=True)
            if rows and latest:          # only when something was added in this period
                rows = await self.lists.latest(series)
            lists[series] = rows
        claim = f"latest_{kind}" if latest else kind
        built: dict[tuple[bool, bool], tuple] = {}
        for chat_id, with_poster in targets:
            if not await ctx.chats.digest_claim(chat_id, claim, key):
                continue
            for series, rows in lists.items():
                if not rows:
                    continue
                if (series, with_poster) not in built:
                    built[(series, with_poster)] = await self.lists.build(
                        rows, series, kind, with_poster, latest)
                try:
                    await self.lists.send(chat_id, built[(series, with_poster)])
                except Exception as exc:
                    log.warning("%s to %s failed: %r", setting, chat_id, exc)
                    break


def register(app, ctx: AppContext, lists: TopLists) -> None:
    cfg = ctx.cfg
    last_used: dict[int, float] = {}

    @app.on_message(filters.command(["top", "topseries", "latest", "latestseries"])
                    & (filters.group | filters.private))
    async def top_cmd(client, message):
        user, chat = message.from_user, message.chat
        if user is None or user.id in ctx.banned:
            return
        private = chat.type == enums.ChatType.PRIVATE
        if private and not (ctx.flags.pm_search or ctx.is_admin(user.id)):
            return
        if not private and chat.id not in ctx.approved:
            return
        now = time.monotonic()
        if now - last_used.get(chat.id, -1e9) < cfg.top_cooldown_seconds:
            return
        last_used[chat.id] = now
        if len(last_used) > 5000:
            last_used.clear()
        name = message.command[0].lower()
        series, latest = name.endswith("series"), name.startswith("latest")
        kind = _ALIASES.get(message.command[1].lower(), "weekly") if len(message.command) > 1 else "weekly"
        settings = await ctx.chats.settings(chat.id)
        rows = await (lists.latest(series) if latest else lists.entries(series, kind))
        if not rows:
            sent = await ctx.sender.call(chat.id, message.reply_text,
                                         script.NOTHING_YET if latest else script.NO_UPLOADS)
        else:
            built = await lists.build(rows, series, kind, bool(settings["top_poster"]), latest)
            sent = await lists.send(chat.id, built)
        delay = 0 if (private and not ctx.flags.pm_auto_delete) else int(settings["auto_delete"])
        await ctx.scheduler.schedule(chat.id, [getattr(sent, "id", None), message.id], delay)
