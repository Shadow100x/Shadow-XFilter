"""/broadcast: copy a message to users, premium users, groups or everyone."""
from __future__ import annotations

import asyncio
import html
import logging
import time
from dataclasses import dataclass

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.format import fmt_duration, mention
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
AUDIENCES = ("users", "premium", "groups", "all")
_RATE = 20                                    # messages per second, under Telegram's ~30/s limit
_USER_GONE = {"UserIsBlocked", "InputUserDeactivated", "UserDeactivated", "UserDeactivatedBan", "PeerIdInvalid"}
_CHAT_GONE = {"ChannelPrivate", "ChannelInvalid", "ChatInvalid", "PeerIdInvalid"}


@dataclass
class BroadcastState:
    admin: int
    chat: int
    msg_id: int
    audience: str
    pin: bool
    total: int
    started: bool = False


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))
    lock = asyncio.Lock()
    cancel = asyncio.Event()

    async def premium_ids() -> list[int]:
        rows = await ctx.premium.active(100_000)
        return await ctx.users.filter_started([r["_id"] for r in rows]) if rows else []

    async def count(audience: str) -> int:
        n = 0
        if audience in ("users", "all"):
            n += await ctx.users.count_started()
        if audience == "premium":
            n += len(await premium_ids())
        if audience in ("groups", "all"):
            n += len(ctx.approved)
        return n

    async def targets(audience: str):
        if audience in ("users", "all"):
            async for uid in ctx.users.started_ids():
                yield "user", uid
        if audience == "premium":
            for uid in await premium_ids():
                yield "user", uid
        if audience in ("groups", "all"):
            for cid in list(ctx.approved):
                yield "group", cid

    @app.on_message(filters.private & filters.command("send") & admin)
    async def send_one(client, message):
        """Reply to any message with /send user_id (or @username) to deliver it."""
        reply = message.reply_to_message
        if reply is None or len(message.command) < 2:
            return await message.reply_text(script.SEND_USAGE, parse_mode=_HTML)
        target = message.command[1]
        try:
            user = await client.get_users(int(target) if target.lstrip("-").isdigit() else target)
            if not await ctx.users.exists(user.id):
                return await message.reply_text(script.SEND_NOT_STARTED, parse_mode=_HTML)
            await ctx.sender.call(user.id, reply.copy, user.id)
        except Exception as exc:
            return await message.reply_text(
                script.SEND_ERROR.format(error=html.escape(type(exc).__name__)), parse_mode=_HTML)
        await message.reply_text(script.SEND_DONE.format(user=mention(user.id, user.first_name)),
                                 parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("broadcast") & admin)
    async def broadcast_cmd(client, message):
        reply = message.reply_to_message
        if reply is None:
            return await message.reply_text(script.BROADCAST_USAGE, parse_mode=_HTML)
        args = [a.lower() for a in message.command[1:]]
        audience = next((a for a in args if a in AUDIENCES), "users")
        if lock.locked():
            return await message.reply_text(script.BROADCAST_BUSY, parse_mode=_HTML)
        total = await count(audience)
        if not total:
            return await message.reply_text(script.BROADCAST_EMPTY, parse_mode=_HTML)
        state = BroadcastState(message.from_user.id, message.chat.id, reply.id, audience, "pin" in args, total)
        key = ctx.searches.put(state)
        markup = InlineKeyboardMarkup([[btn(script.BTN_SEND, style="success", callback_data=f"bc|ok|{key}"),
                                        btn(script.BTN_CANCEL, style="danger", callback_data=f"bc|no|{key}")]])
        await message.reply_text(
            script.BROADCAST_CONFIRM.format(audience=audience, total=total,
                                            eta=fmt_duration(max(total // _RATE, 1))),
            reply_markup=markup, parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("broadcast_cancel") & admin)
    async def cancel_cmd(client, message):
        cancel.set()
        await message.reply_text(script.BROADCAST_STOPPING, parse_mode=_HTML)

    @app.on_callback_query(filters.regex(r"^bc\|"))
    async def confirm(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        _, action, key = cq.data.split("|")
        state = ctx.searches.get(key)
        if not isinstance(state, BroadcastState) or state.started:
            return await cq.answer(script.EXPIRED_ADMIN_ALRT, show_alert=True)
        if action == "no":
            state.started = True
            await cq.message.edit_text(script.BROADCAST_CANCELLED, parse_mode=_HTML)
            return await cq.answer()
        if lock.locked():
            return await cq.answer(script.BROADCAST_BUSY_ALRT, show_alert=True)
        state.started = True
        await cq.answer(script.STARTED_ALRT)
        await cq.message.edit_text(script.BROADCAST_STARTING, parse_mode=_HTML)
        asyncio.create_task(run(client, state, cq.message))

    async def run(client, state: BroadcastState, status) -> None:
        counts = {"sent": 0, "blocked": 0, "left": 0, "failed": 0}
        started = last_edit = time.monotonic()

        def panel(current: str) -> str:
            done = sum(counts.values())
            return script.BROADCAST_PANEL_TXT.format(
                total=state.total, elapsed=fmt_duration(int(time.monotonic() - started)),
                status=current, percent=min(done * 100 // state.total, 100),
                audience=html.escape(state.audience), **counts)

        async def one(kind: str, cid: int) -> None:
            try:
                copied = await ctx.sender.call(cid, client.copy_message, cid, state.chat, state.msg_id)
                counts["sent"] += 1
                if kind == "group" and state.pin:
                    try:
                        await client.pin_chat_message(cid, copied.id, disable_notification=True)
                    except Exception:  # no pin rights
                        pass
            except Exception as exc:
                name = type(exc).__name__
                if kind == "user" and name in _USER_GONE:
                    await ctx.users.mark_blocked(cid)
                    counts["blocked"] += 1
                elif kind == "group" and name in _CHAT_GONE:
                    await ctx.chats.set_status(cid, "left")
                    ctx.approved.discard(cid)
                    counts["left"] += 1
                else:
                    counts["failed"] += 1
                    log.info("broadcast to %s failed: %s", cid, name)

        async def flush(batch: list) -> None:
            nonlocal last_edit
            if not batch:
                return
            began = time.monotonic()
            await asyncio.gather(*(one(*item) for item in batch), return_exceptions=True)
            # one batch per second keeps us at _RATE messages/s without waiting on each reply
            await asyncio.sleep(max(0.0, len(batch) / _RATE - (time.monotonic() - began)))
            if time.monotonic() - last_edit > 5:
                last_edit = time.monotonic()
                try:
                    await ctx.sender.edit(status.chat.id, status.edit_text, panel(script.STATUS_SENDING),
                                          parse_mode=_HTML)
                except Exception:
                    pass

        async with lock:
            cancel.clear()
            batch: list = []
            async for item in targets(state.audience):
                if cancel.is_set():
                    break
                batch.append(item)
                if len(batch) >= _RATE:
                    await flush(batch)
                    batch = []
            if not cancel.is_set():
                await flush(batch)
            stopped = cancel.is_set()
        report = panel(script.STATUS_STOPPED if stopped else script.STATUS_DONE)
        for chat in {status.chat.id, ctx.cfg.log_channel}:
            try:
                await ctx.sender.call(chat, client.send_message, chat, report, parse_mode=_HTML)
            except Exception:
                pass
