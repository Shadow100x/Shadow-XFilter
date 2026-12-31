"""Admin commands, group approval flow, restart."""
from __future__ import annotations

import html
import io
import logging
import os
import sys
import time

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.format import fmt_duration, mention
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    admin = filters.user(list(cfg.admin_ids))

    @app.on_message(filters.private & filters.command("stats") & admin)
    async def stats(client, message):
        counts = await ctx.files.counts()
        usage = await ctx.pool.usage_report()
        blocks = []
        for (i, used), n in zip(usage, counts):
            mb = None if used is None else used / 1024 / 1024
            blocks.append(script.STATUS_DB_TXT.format(
                n=i + 1, files=f"{n:,}", used="n/a" if mb is None else f"{mb:.1f} MB", cap=cfg.db_size_cap_mb,
                free="n/a" if mb is None else f"{max(cfg.db_size_cap_mb - mb, 0):.1f}"))
        rq = await ctx.requests.counts()
        ct = await ctx.files.counters()
        text = script.STATUS_TXT.format(
            users=await ctx.users.count(), banned=await ctx.users.banned_count(),
            blocked=await ctx.users.blocked_count(), premium=await ctx.premium.count_active(),
            approved=await ctx.chats.count("approved"), pending=await ctx.chats.count("pending"),
            db_blocks="\n".join(blocks), total_files=f"{sum(counts):,}", channels=len(ctx.channel_ids),
            dupes=ct.get("duplicates_removed", 0),
            open=rq["open"], notified=rq["notified"], queued=await ctx.schedule.pending(),
            uptime=fmt_duration(time.time() - ctx.started_at))
        await message.reply_text(text, parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("ban") & admin)
    async def ban(client, message):
        try:
            user_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.BAN_USAGE)
        if ctx.is_admin(user_id):
            return await message.reply_text(script.BAN_ADMIN)
        await ctx.users.ban(user_id, " ".join(message.command[2:]))
        ctx.banned.add(user_id)
        await message.reply_text(script.BANNED_DONE.format(user_id=user_id))

    @app.on_message(filters.private & filters.command("unban") & admin)
    async def unban(client, message):
        try:
            user_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.UNBAN_USAGE)
        ok = await ctx.users.unban(user_id)
        ctx.banned.discard(user_id)
        await message.reply_text(script.UNBAN_DONE if ok else script.UNBAN_UNKNOWN)

    @app.on_message(filters.private & filters.command("chats") & admin)
    async def chats(client, message):
        if len(message.command) > 1 and message.command[1].lower() == "export":
            rows = await ctx.chats.list(("pending", "approved", "disabled", "left"), limit=100_000)
            text = "\n".join(["id | title | status"] + [f"{r['_id']} | {r.get('title', '')} | {r['status']}"
                                                          for r in rows])
            bio = io.BytesIO(text.encode())
            bio.name = "chats.txt"
            return await client.send_document(message.chat.id, bio, caption=script.CHATS_CAPTION.format(count=len(rows)))
        rows = await ctx.chats.list(("pending", "approved", "disabled"))
        lines = [f"• <code>{r['_id']}</code> {html.escape(r.get('title') or '')} — {r['status']}"
                 for r in rows]
        await message.reply_text(script.CHATS_TXT.format(lines="\n".join(lines) or script.NONE_YET),
                                 parse_mode=_HTML)

    async def _set_status(chat_id: int, status: str, reason: str = "") -> None:
        await ctx.chats.set_status(chat_id, status, reason)
        (ctx.approved.add if status == "approved" else ctx.approved.discard)(chat_id)

    @app.on_message(filters.private & filters.command(["approve", "disable"]) & admin)
    async def approve_disable(client, message):
        cmd = message.command[0].lower()
        try:
            chat_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.CHAT_STATUS_USAGE.format(cmd=cmd))
        if await ctx.chats.get(chat_id) is None:
            return await message.reply_text(script.UNKNOWN_GROUP)
        await _set_status(chat_id, "approved" if cmd == "approve" else "disabled",
                          " ".join(message.command[2:]))
        await message.reply_text(script.APPROVED_DONE if cmd == "approve" else script.DISABLED_DONE)

    @app.on_message(filters.group & filters.new_chat_members)
    async def joined(client, message):
        if not any(getattr(u, "is_self", False) for u in message.new_chat_members):
            return
        chat = message.chat
        status = await ctx.chats.mark_pending(chat.id, chat.title or str(chat.id))
        if status == "approved":
            ctx.approved.add(chat.id)
            return
        if status == "disabled":
            try:
                await ctx.sender.call(chat.id, message.reply_text, script.CHAT_RESTRICTED_TXT, parse_mode=_HTML)
            except Exception:
                pass
            return
        try:
            members = await client.get_chat_members_count(chat.id)
        except Exception:
            members = script.UNKNOWN
        buttons = InlineKeyboardMarkup([[
            btn(script.BTN_APPROVE, style="success", callback_data=f"ap|{chat.id}"),
            btn(script.BTN_REJECT, style="danger", callback_data=f"rj|{chat.id}")]])
        try:
            await ctx.sender.call(
                cfg.log_channel, client.send_message, cfg.log_channel,
                script.LOG_TEXT_G.format(
                    title=html.escape(chat.title or ""), chat_id=chat.id, members=members,
                    added_by=(mention(message.from_user.id, message.from_user.first_name)
                              if message.from_user else script.UNKNOWN)),
                reply_markup=buttons, parse_mode=_HTML)
        except Exception:
            log.exception("could not post approval request to LOG_CHANNEL")
        sent = await ctx.sender.call(chat.id, message.reply_text,
                                     script.BOT_ADD_TXT.format(title=html.escape(chat.title or "")),
                                     parse_mode=_HTML)
        await ctx.scheduler.schedule(chat.id, [sent.id], 60)

    @app.on_message(filters.group & filters.left_chat_member)
    async def left(client, message):
        if getattr(message.left_chat_member, "is_self", False):
            await _set_status(message.chat.id, "left")

    @app.on_callback_query(filters.regex(r"^(ap|rj)\|"))
    async def approval(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        action, raw = cq.data.split("|")
        chat_id = int(raw)
        who = html.escape(cq.from_user.first_name or "admin")
        if action == "ap":
            await _set_status(chat_id, "approved")
            note = script.APPROVED_BY.format(who=who)
            try:
                sent = await ctx.sender.call(chat_id, client.send_message, chat_id,
                                             script.GROUP_APPROVED_TXT, parse_mode=_HTML)
                await ctx.scheduler.schedule(chat_id, [sent.id], 60)
            except Exception:
                pass
        else:
            await _set_status(chat_id, "disabled", "rejected")
            note = script.REJECTED_BY.format(who=who)
            try:
                await ctx.sender.call(chat_id, client.send_message, chat_id, script.LEAVE_CHAT_TXT,
                                      parse_mode=_HTML)
            except Exception:  # leave even if the goodbye can't be sent
                pass
            try:
                await client.leave_chat(chat_id)
            except Exception:
                pass
        try:
            await cq.message.edit_text(f"{cq.message.text.html}\n\n{note}", parse_mode=_HTML)
        except Exception:
            pass
        await cq.answer(script.DONE_ALRT)

    @app.on_message(filters.private & filters.command("restart") & admin)
    async def restart(client, message):
        await message.reply_text(script.RESTARTING_TXT.format(who=message.from_user.mention), parse_mode=_HTML)
        log.info("restart requested by %s", message.from_user.id)
        os.execl(sys.executable, sys.executable, "-m", "bot")
