"""Owner tools: user lists and exports, log files, and deleting indexed files."""
from __future__ import annotations

import html
import io
import logging
from dataclasses import dataclass

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.logs import buffer
from bot.services.chat.format import human_size
from bot.services.search.query import parse_query
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


@dataclass
class DeleteState:
    owner: int
    flt: dict
    total: int
    done: bool = False


def _file(text: str, name: str) -> io.BytesIO:
    bio = io.BytesIO(text.encode())
    bio.name = name
    return bio


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))

    # ---------------------------------------------------------------- user lists
    @app.on_message(filters.private & filters.command("users") & admin)
    async def users_cmd(client, message):
        if len(message.command) > 1 and message.command[1].lower() == "export":
            lines = ["id | name | status | first_seen"]
            async for u in ctx.users.iter_all():
                status = "banned" if u.get("banned") else "blocked" if u.get("blocked") else \
                    "started" if u.get("started") else "known"
                lines.append(f"{u['_id']} | {u.get('name', '')} | {status} | {u.get('first_seen', '')}")
            return await client.send_document(message.chat.id, _file("\n".join(lines), "users.txt"),
                                              caption=script.USERS_CAPTION.format(count=len(lines) - 1))
        s = await ctx.users.stats()
        await message.reply_text(script.USERS_TXT.format(premium=await ctx.premium.count_active(), **s),
                                 parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("bannedusers") & admin)
    async def banned_cmd(client, message):
        rows = await ctx.users.banned_list()
        lines = [f"• <code>{r['_id']}</code> {html.escape(r.get('name', ''))} {html.escape(r.get('ban_reason', ''))}"
                 for r in rows]
        await message.reply_text(script.BANNED_USERS_TXT.format(lines="\n".join(lines) or script.NONE),
                                 parse_mode=_HTML)

    # ----------------------------------------------------------------------- logs
    @app.on_message(filters.private & filters.command("logs") & admin)
    async def logs_cmd(client, message):
        args = [a.lower() for a in message.command[1:]]
        errors = "errors" in args
        count = next((min(int(a), 2000) for a in args if a.isdigit()), 200)
        text = buffer.tail(count, errors_only=errors)
        if not text:
            return await message.reply_text(script.LOGS_EMPTY)
        await client.send_document(message.chat.id, _file(text, "bot.log"),
                                   caption=(script.LOGS_ERRORS_CAPTION if errors else script.LOGS_CAPTION).format(count=count))

    # ----------------------------------------------------- deleting indexed files
    async def _ask(message, flt: dict, label: str) -> None:
        total = await ctx.files.count(flt)
        if not total:
            return await message.reply_text(script.DELETE_NO_MATCH)
        examples = "\n".join(f"• {html.escape(f['file_name'])} ({human_size(f['file_size'])})"
                             for f in await ctx.files.sample(flt, 5))
        key = ctx.searches.put(DeleteState(message.from_user.id, flt, total))
        markup = InlineKeyboardMarkup([[btn(script.BTN_DELETE_N.format(count=total), style="danger", callback_data=f"dl|ok|{key}"),
                                        btn(script.BTN_CANCEL, callback_data=f"dl|no|{key}")]])
        await message.reply_text(script.DELETE_CONFIRM.format(total=total, label=label, examples=examples),
                                 reply_markup=markup, parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("delete") & admin)
    async def delete_cmd(client, message):
        reply = message.reply_to_message
        if reply is not None:                              # a file the bot sent earlier
            media = reply.video or reply.document or reply.audio
            if media is None:
                return await message.reply_text(script.DELETE_REPLY_FILE)
            return await _ask(message, {"_id": media.file_unique_id}, script.LABEL_EXACT_FILE)
        tokens = parse_query(" ".join(message.command[1:]))
        if not tokens:
            return await message.reply_text(script.DELETE_USAGE, parse_mode=_HTML)
        await _ask(message, {"tokens": {"$all": tokens}}, script.LABEL_KEYWORDS.format(words=html.escape(" ".join(tokens))))

    @app.on_message(filters.private & filters.command("purge") & admin)
    async def purge_cmd(client, message):
        try:
            channel = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.PURGE_USAGE, parse_mode=_HTML)
        await _ask(message, {"chat_id": channel}, script.LABEL_CHANNEL.format(channel=channel))

    @app.on_callback_query(filters.regex(r"^dl\|"))
    async def delete_confirm(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        _, action, key = cq.data.split("|")
        state = ctx.searches.get(key)
        if not isinstance(state, DeleteState) or state.done:
            return await cq.answer(script.EXPIRED_ADMIN_ALRT, show_alert=True)
        state.done = True
        if action == "no":
            await cq.message.edit_text(script.DELETE_CANCELLED, parse_mode=_HTML)
            return await cq.answer()
        await cq.answer(script.STARTED_ALRT)
        await cq.message.edit_text(script.DELETING_TXT.format(total=state.total), parse_mode=_HTML)
        removed = 0
        async for db, docs in ctx.files.iter_batches(state.flt):
            removed += await ctx.files.delete_docs(db, docs)
        await cq.message.edit_text(script.DELETED_TXT.format(removed=removed), parse_mode=_HTML)
