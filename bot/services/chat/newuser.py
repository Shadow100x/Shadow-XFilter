"""Tell the log channel about a first-time user."""
from __future__ import annotations

import logging

from pyrogram import enums

from bot.Script import script
from bot.services.chat.format import mention

log = logging.getLogger(__name__)


async def log_new_user(ctx, client, user) -> None:
    chat = ctx.cfg.log_channel
    try:
        await ctx.sender.call(chat, client.send_message, chat, script.LOG_TEXT_P.format(
            user_id=user.id, mention=mention(user.id, user.first_name or "")),
            parse_mode=enums.ParseMode.HTML)
    except Exception as exc:       # never keep the user waiting over a log message
        log.warning("could not log new user to LOG_CHANNEL: %r", exc)
