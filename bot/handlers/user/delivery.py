"""Send an indexed file to a user (shared by deep links and PM buttons)."""
from __future__ import annotations

import html

import logging
import time

from pyrogram import enums
from pyrogram.types import InlineKeyboardMarkup

from bot.services.chat.fonts import styled
from bot.context import AppContext
from bot.services.chat.format import fmt_duration, render_caption
from bot.services.media.streamlink import make_token
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)


def _link_buttons(ctx: AppContext, unique_id: str):
    """Watch / Download buttons for a delivered file (needs a public URL)."""
    cfg, flags = ctx.cfg, ctx.flags
    if not cfg.public_url or not (flags.stream or flags.download):
        return None
    token = make_token(cfg.bot_token, unique_id, int(time.time()) + cfg.stream_link_hours * 3600)
    row = []
    if flags.stream:
        row.append(btn(script.BTN_WATCH, url=f"{cfg.public_url}/watch/{token}"))
    if flags.download:
        row.append(btn(script.BTN_DOWNLOAD, url=f"{cfg.public_url}/download/{token}"))
    return InlineKeyboardMarkup([row])


async def deliver(ctx: AppContext, client, user_id: int, unique_id: str, *,
                  skip_gate: bool = False, announce: bool = True):
    """Send a file to a user; returns the sent message, or None if it wasn't sent.

    `skip_gate`: the caller already ran the access checks (Send All).
    `announce`: send the auto-delete notice; Send All sends one notice for the batch.
    """
    if not skip_gate and ctx.gate is not None and not await ctx.gate(client, user_id, unique_id):
        return None                       # a join / verification prompt was sent instead
    doc = await ctx.files.get(unique_id)
    if doc is None:
        await ctx.sender.call(user_id, client.send_message, user_id,
                              script.FILE_GONE_TXT, parse_mode=enums.ParseMode.HTML)
        return None
    try:
        caption = render_caption(
            ctx.cfg.file_caption or script.CAPTION, doc, font=ctx.flags.result_font,
            html_extra={"search_group": script.CAPTION_SEARCH_GROUP.format(
                url=html.escape(ctx.cfg.group_url)) if ctx.cfg.group_url else ""},
            bot_username=ctx.bot_username,
            bot_name=styled((ctx.bot_name or ctx.bot_username).lower(), "smallcaps"),
            updates_url=ctx.cfg.updates_url,
            support_url=ctx.cfg.support_url)
        options = dict(caption=caption, parse_mode=enums.ParseMode.HTML,
                       protect_content=ctx.flags.protect_content,
                       reply_markup=_link_buttons(ctx, unique_id))
        sent = None
        if doc.get("cover"):                    # keep the custom thumbnail
            try:
                sent = await ctx.sender.call(user_id, client.send_video, user_id, doc["file_id"],
                                             video_cover=doc["cover"], **options)
            except Exception as exc:
                log.info("could not send %s with its thumbnail: %r", unique_id, exc)
        if sent is None:
            sent = await ctx.sender.call(user_id, client.send_cached_media, user_id, doc["file_id"],
                                         **options)
    except Exception as exc:
        log.warning("could not send %s to %s: %r", unique_id, user_id, exc)
        if type(exc).__name__ in {"UserIsBlocked", "InputUserDeactivated", "PeerIdInvalid"}:
            return None
        await ctx.sender.call(user_id, client.send_message, user_id,
                              script.SEND_FAILED_TXT, parse_mode=enums.ParseMode.HTML)
        return None

    try:
        await ctx.files.bump_downloads(unique_id)       # feeds the Top 10 ranking
    except Exception:  # statistics must never block delivery
        log.debug("download counter failed", exc_info=True)
    delay = ctx.cfg.auto_delete_seconds if ctx.flags.pm_auto_delete else 0
    if announce and delay > 0:
        notice = await ctx.sender.call(
            user_id, client.send_message, user_id,
            script.DEL_MSG.format(duration=fmt_duration(delay)),
            parse_mode=enums.ParseMode.HTML)
        await ctx.scheduler.schedule(user_id, [sent.id, notice.id], delay)
    return sent
