"""Bad-word approvals, /badword management and /reclean."""
from __future__ import annotations

import asyncio
import html
import logging

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.search.indexer import (
    DERIVED_FIELDS,
    OPTIONAL_FIELDS,
    ORIG_FIELDS,
    rebuild_doc,
    slim,
)
from bot.services.search.cleaner import _core
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


def _short(words: list[str], limit: int = 1500) -> str:
    """A list that fits in one Telegram message."""
    text = ", ".join(words)
    if len(text) > limit:
        text = text[:limit].rsplit(", ", 1)[0] + " …"
    return html.escape(text)


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    admin = filters.user(list(cfg.admin_ids))
    reclean_lock = asyncio.Lock()

    async def announce(candidate: dict) -> None:
        word = candidate["word"]
        text = script.BADWORD_SUGGEST.format(word=html.escape(word), count=candidate["count"],
                                             titles=candidate["titles"])
        markup = InlineKeyboardMarkup([[btn(script.BTN_REMOVE_WORD, style="success", callback_data=f"bw|ok|{word}"),
                                        btn(script.BTN_KEEP_WORD, style="danger", callback_data=f"bw|no|{word}")]])
        try:
            await ctx.sender.call(cfg.log_channel, app.send_message, cfg.log_channel, text,
                                  reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not send bad-word approval to LOG_CHANNEL: %r", exc)

    ctx.announce_bad_word = announce

    async def reclean(flt: dict, progress=None) -> tuple[int, int]:
        """Re-derive names/captions/tokens of stored files; returns (checked, changed)."""
        checked = changed = 0
        async with reclean_lock:
            async for db, docs in ctx.files.iter_batches(flt):
                for doc in docs:
                    checked += 1
                    new = rebuild_doc(doc, ctx.cleaner, cfg.index_caption)
                    if new is None:
                        continue
                    new = slim(new)
                    sets = {k: new[k] for k in DERIVED_FIELDS + OPTIONAL_FIELDS + ORIG_FIELDS
                            if k in new and new[k] != doc.get(k)}
                    unsets = [k for k in OPTIONAL_FIELDS + ORIG_FIELDS
                              if k not in new and k in doc]
                    if sets or unsets:
                        await ctx.files.apply_update(db, doc, sets, unsets)
                        changed += 1
                await asyncio.sleep(0.05)       # stay gentle on the database
                if progress:
                    await progress(checked, changed)
        return checked, changed

    ctx.reclean = reclean

    async def reclean_for_word(word: str, notify_chat: int | None = None) -> None:
        checked, changed = await reclean({"tokens": word})
        log.info("reclean for %r: checked %d, changed %d", word, checked, changed)
        if notify_chat:
            try:
                await ctx.sender.call(notify_chat, app.send_message, notify_chat,
                                      script.BADWORD_CLEANED.format(count=changed, word=html.escape(word)),
                                      parse_mode=_HTML)
            except Exception:
                pass

    @app.on_callback_query(filters.regex(r"^bw\|"))
    async def approval(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        _, action, word = cq.data.split("|", 2)
        who = html.escape(cq.from_user.first_name or "admin")
        if action == "ok":
            await ctx.badwords.add(word)
            ctx.cleaner.add(word)
            note = script.BADWORD_APPROVED.format(who=who, word=html.escape(word))
            asyncio.create_task(reclean_for_word(word, cq.message.chat.id))
        else:
            await ctx.badwords.reject(word)
            ctx.cleaner.protect(word)
            note = script.BADWORD_REJECTED.format(who=who, word=html.escape(word))
        try:
            await cq.message.edit_text(f"{cq.message.text.html}\n\n{note}", parse_mode=_HTML)
        except Exception:
            pass
        await cq.answer(script.DONE_ALRT)

    @app.on_message(filters.private & filters.command("badword") & admin)
    async def badword_cmd(client, message):
        parts = message.text.split(None, 2)
        action = parts[1].lower() if len(parts) > 1 else ""
        rest = parts[2].strip() if len(parts) > 2 else ""
        if action in ("add", "remove") and rest:
            word = _core(rest)
            if not word:
                return await message.reply_text(script.BADWORD_UNUSABLE)
            if action == "add":
                await ctx.badwords.add(word)
                ctx.cleaner.add(word)
                asyncio.create_task(reclean_for_word(word, message.chat.id))
                return await message.reply_text(script.BADWORD_ADDED.format(word=html.escape(word)),
                                                parse_mode=_HTML)
            ctx.cleaner.remove(word)
            ok = await ctx.badwords.remove(word)
            return await message.reply_text(script.BADWORD_REMOVED if ok else script.BADWORD_NOT_LISTED)
        if action == "clearpending":
            count = await ctx.badwords.clear_pending()
            return await message.reply_text(script.BADWORD_CLEARED.format(count=count), parse_mode=_HTML)
        if action == "approveall":
            words = [p["_id"] for p in await ctx.badwords.pending()]
            if not words:
                return await message.reply_text(script.BADWORD_NONE_PENDING)
            if rest.lower() != "confirm":
                return await message.reply_text(script.BADWORD_APPROVE_ASK.format(
                    count=len(words), words=_short(words)), parse_mode=_HTML)
            for word in words:
                await ctx.badwords.add(word)
                ctx.cleaner.add(word)
            await message.reply_text(script.BADWORD_APPROVED_ALL.format(count=len(words)),
                                     parse_mode=_HTML)

            async def clean_all() -> None:
                _, changed = await reclean({"tokens": {"$in": words}})
                await message.reply_text(script.BADWORD_APPROVED_ALL_DONE.format(count=changed),
                                         parse_mode=_HTML)

            asyncio.create_task(clean_all())
            return
        if action == "test" and rest:
            res = ctx.cleaner.clean_filename(rest)
            return await message.reply_text(script.BADWORD_TEST.format(
                before=html.escape(rest), after=html.escape(res.text),
                removed=html.escape(", ".join(res.removed)) or script.NOTHING), parse_mode=_HTML)
        await message.reply_text(script.BADWORD_USAGE, parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("badwords") & admin)
    async def badwords_cmd(client, message):
        approved = await ctx.badwords.approved()
        pending = [p["_id"] for p in await ctx.badwords.pending()]
        await message.reply_text(script.BADWORDS_TXT.format(
            count=len(approved), approved=html.escape(", ".join(approved)) or script.NONE,
            pending=_short(pending) or script.NONE), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("reclean") & admin)
    async def reclean_cmd(client, message):
        if reclean_lock.locked():
            return await message.reply_text(script.RECLEAN_BUSY, parse_mode=_HTML)
        status = await message.reply_text(script.RECLEAN_START, parse_mode=_HTML)

        async def progress(checked: int, changed: int) -> None:
            if checked % 3000 < 300:
                try:
                    await ctx.sender.edit(status.chat.id, status.edit_text,
                                          script.RECLEAN_PROGRESS.format(checked=checked, changed=changed),
                                          parse_mode=_HTML)
                except Exception:
                    pass

        async def job() -> None:
            checked, changed = await reclean({}, progress)
            await ctx.sender.call(status.chat.id, status.edit_text,
                                  script.RECLEAN_DONE.format(checked=checked, changed=changed), parse_mode=_HTML)

        asyncio.create_task(job())
