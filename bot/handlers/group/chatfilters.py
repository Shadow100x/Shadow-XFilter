"""Keyword filters: per group (group admins) and global (bot owner)."""
from __future__ import annotations

import html
import logging
import re

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup, LinkPreviewOptions

from bot.context import AppContext
from bot.services.chat.ui import btn
from bot.handlers.common import is_chat_admin
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_BUTTON = re.compile(r"\[([^\]]+)\]\(buttonurl:([^)\s]+)\)")
_MEDIA = ("photo", "video", "document", "audio", "animation")
_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)


def parse_buttons(text: str) -> tuple[str, list[list[str]]]:
    """Split "Text [Label](buttonurl:https://x)" into text and [[label, url], ...]."""
    buttons = [[m.group(1), m.group(2)] for m in _BUTTON.finditer(text)
               if m.group(2).startswith(("http://", "https://", "tg://", "t.me/"))]
    return _BUTTON.sub("", text).strip(), buttons


def _markup(buttons: list[list[str]]):
    if not buttons:
        return None
    return InlineKeyboardMarkup([[btn(label, url=url if url.startswith(("http", "tg:")) else f"https://{url}")]
                                 for label, url in buttons])


def _media_of(message) -> tuple[str, str | None]:
    for kind in _MEDIA:
        media = getattr(message, kind, None)
        if media is not None:
            return kind, media.file_id
    return "text", None


def register(app, ctx: AppContext) -> None:
    owner = filters.user(list(ctx.cfg.admin_ids))
    keyword_cache: dict[int, list[str]] = {}

    async def keywords(chat_id: int) -> list[str]:
        if chat_id not in keyword_cache:
            if len(keyword_cache) > 2000:
                keyword_cache.clear()
            keyword_cache[chat_id] = await ctx.filters_repo.keywords(chat_id)
        return keyword_cache[chat_id]

    async def try_filter(client, message) -> bool:
        """Reply with a matching filter; True when one matched (so no search runs)."""
        low = (message.text or "").lower()
        for scope in (message.chat.id, 0):
            for kw in await keywords(scope):
                if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", low):
                    doc = await ctx.filters_repo.get(scope, kw)
                    if doc:
                        await _send(client, message.chat.id, doc)
                        return True
        return False

    ctx.try_filter = try_filter

    async def _send(client, chat_id: int, doc: dict) -> None:
        markup = _markup(doc.get("buttons") or [])
        text = doc.get("text") or ""
        try:
            if doc.get("kind") == "text" or not doc.get("file_id"):
                sent = await ctx.sender.call(chat_id, client.send_message, chat_id, text or "…",
                                             reply_markup=markup, parse_mode=_HTML,
                                             link_preview_options=_NO_PREVIEW)
            else:
                sent = await ctx.sender.call(chat_id, client.send_cached_media, chat_id, doc["file_id"],
                                             caption=text, reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            log.warning("filter reply failed in %s: %r", chat_id, exc)
            return
        delay = int((await ctx.chats.settings(chat_id))["auto_delete"])
        await ctx.scheduler.schedule(chat_id, [sent.id], delay)

    async def _add(message, scope: int) -> None:
        parts = (message.text or message.caption or "").split(None, 2)
        if len(parts) < 2:
            return await message.reply_text(script.FILTER_USAGE, parse_mode=_HTML)
        keyword = parts[1].lower()
        reply = message.reply_to_message
        kind, file_id, text = "text", None, parts[2] if len(parts) > 2 else ""
        if reply is not None:
            kind, file_id = _media_of(reply)
            body = reply.caption if kind != "text" else reply.text
            text = body.html if body else text
        if kind == "text" and not text:
            return await message.reply_text(script.FILTER_NO_TEXT)
        text, buttons = parse_buttons(text)
        await ctx.filters_repo.save(scope, keyword, {"kind": kind, "file_id": file_id, "text": text,
                                                     "buttons": buttons})
        keyword_cache.pop(scope, None)
        await message.reply_text(script.FILTER_SAVED.format(keyword=html.escape(keyword)), parse_mode=_HTML)

    async def _list(message, scope: int, title: str) -> None:
        kws = await ctx.filters_repo.keywords(scope)
        lines = "\n".join(f"• <code>{html.escape(k)}</code>" for k in kws)
        await message.reply_text(script.FILTERS_TXT.format(title=title, lines=lines or script.NONE), parse_mode=_HTML)

    async def _stop(message, scope: int) -> None:
        if len(message.command) < 2:
            return await message.reply_text(script.FILTER_STOP_USAGE, parse_mode=_HTML)
        ok = await ctx.filters_repo.delete(scope, message.command[1].lower())
        keyword_cache.pop(scope, None)
        await message.reply_text(script.FILTER_REMOVED if ok else script.FILTER_MISSING)

    async def _group_ok(client, message) -> bool:
        user = message.from_user
        if user is None or message.chat.id not in ctx.approved:
            return False
        return await is_chat_admin(ctx, client, message.chat.id, user.id)

    @app.on_message(filters.group & filters.command("filter"))
    async def filter_cmd(client, message):
        if await _group_ok(client, message):
            await _add(message, message.chat.id)

    @app.on_message(filters.group & filters.command("filters"))
    async def filters_cmd(client, message):
        if message.chat.id in ctx.approved:
            await _list(message, message.chat.id, script.FILTERS_GROUP_TITLE)

    @app.on_message(filters.group & filters.command("stop"))
    async def stop_cmd(client, message):
        if await _group_ok(client, message):
            await _stop(message, message.chat.id)

    @app.on_message(filters.group & filters.command("stopall"))
    async def stopall_cmd(client, message):
        if await _group_ok(client, message):
            count = await ctx.filters_repo.delete_all(message.chat.id)
            keyword_cache.pop(message.chat.id, None)
            await message.reply_text(script.FILTERS_CLEARED.format(count=count))

    @app.on_message(filters.command("gfilter") & owner)
    async def gfilter_cmd(client, message):
        await _add(message, 0)

    @app.on_message(filters.command("gfilters") & owner)
    async def gfilters_cmd(client, message):
        await _list(message, 0, script.FILTERS_GLOBAL_TITLE)

    @app.on_message(filters.command("gstop") & owner)
    async def gstop_cmd(client, message):
        await _stop(message, 0)
