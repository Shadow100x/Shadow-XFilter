"""React to the bot's commands and send the answers as replies to them."""
from __future__ import annotations

import asyncio
import contextvars
import functools
import logging
import random

from pyrogram import filters, types

log = logging.getLogger(__name__)
REACTIONS = ("🤝", "😇", "🤗", "😍", "👍", "🎅", "😐", "🥰", "🤩", "😱", "🤣", "😘", "👏", "😛",
             "😈", "🎉", "⚡️", "🫡", "🤓", "😎", "🏆", "🔥", "🤭", "🌚", "🆒", "👻", "😁")
_SENDERS = ("send_message", "send_photo", "send_document", "send_rich_message")
# (chat id, message id) of the command being handled
_command: contextvars.ContextVar[tuple[int, int] | None] = contextvars.ContextVar("command", default=None)

COMMANDS = frozenset("""about addbutton addpremium admin_cmd admin_cmds alias aliases approve
    badword badwords ban bannedusers botsettings broadcast broadcast_cancel channels chats cleanup clearrequests
    connect delbuttons delete delposter disable disconnect filter filters fsub gencode gfilter
    gfilters gstop help imdb index index_cancel latest latestseries logs myplan noposter
    paysupport plan premium premiumusers purge reclean redeem refer refund releases
    removepremium request requests resetabout resetwelcome restart route routes send setabout
    setdefaultposter setposter setqr setskip settings setwelcome start stats stop stopall tmdb top
    topseries unban users""".split())


def command_of(text: str | None, username: str) -> str | None:
    """The command name, if this text is a command meant for this bot."""
    if not text or not text.startswith("/"):
        return None
    head = text[1:].split(maxsplit=1)
    if not head:
        return None
    name, _, target = head[0].partition("@")
    if target and target.lower() != (username or "").lower():
        return None
    return name.lower() if name.lower() in COMMANDS else None


async def _react(message) -> None:
    for emoji in (random.choice(REACTIONS), "⚡️"):
        try:
            await message.react(emoji, big=True)
            return
        except Exception:      # reaction not allowed in this chat
            pass


def _wrap(send):
    @functools.wraps(send)
    async def wrapper(*args, **kwargs):
        current = _command.get()
        chat_id = args[0] if args else kwargs.get("chat_id")
        if (current and chat_id == current[0] and not kwargs.get("reply_parameters")
                and not kwargs.get("reply_to_message_id")):
            extra = dict(kwargs)
            extra.pop("reply_to_message_id", None)
            if hasattr(types, "ReplyParameters"):
                extra["reply_parameters"] = types.ReplyParameters(message_id=current[1])
            else:
                extra["reply_to_message_id"] = current[1]
            try:
                return await send(*args, **extra)
            except Exception as exc:       # e.g. the command was deleted meanwhile
                if "Flood" in type(exc).__name__:
                    raise
                log.debug("could not reply, sending normally: %r", exc)
        return await send(*args, **kwargs)
    return wrapper


def install(app, ctx) -> None:
    for name in _SENDERS:
        send = getattr(app, name, None)
        if send is not None:
            setattr(app, name, _wrap(send))

    @app.on_message(filters.incoming & (filters.private | filters.group), group=-10)
    async def before(client, message):
        user, chat = message.from_user, message.chat
        name = command_of(message.text or message.caption, ctx.bot_username)
        allowed = name and user is not None and user.id not in ctx.banned
        if allowed and chat.id < 0 and chat.id not in ctx.approved:
            allowed = False
        _command.set((chat.id, message.id) if allowed else None)
        if allowed:
            asyncio.create_task(_react(message))

    @app.on_message(filters.incoming & (filters.private | filters.group), group=100)
    async def after(client, message):
        _command.set(None)
