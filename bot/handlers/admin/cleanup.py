"""/cleanup preview|run: remove exact duplicate files from the index."""
from __future__ import annotations

import asyncio
import html
import logging

from pyrogram import enums, filters

from bot.context import AppContext
from bot.services.media.digest import pick_duplicates
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    admin = filters.user(list(cfg.admin_ids))
    lock = asyncio.Lock()

    async def duplicates(db) -> list[dict]:
        """Rows that /cleanup run would delete from one database."""
        groups = await ctx.files.duplicate_groups(db)
        victims: list[dict] = []
        for i in range(0, len(groups), 200):
            ids = [x for g in groups[i:i + 200] for x in g["ids"]]
            rows = await db.files.find({"_id": {"$in": ids}}).to_list(length=len(ids))
            drop = set(pick_duplicates(rows))
            victims += [r for r in rows if r["_id"] in drop]
        return victims

    async def preview() -> str:
        found = sum([len(await duplicates(db)) for db in ctx.pool.dbs])
        return script.CLEANUP_PREVIEW.format(
            groups=found, dupe_note="" if ctx.flags.dedupe_old_files else script.CLEANUP_DUPE_OFF)

    async def run(status) -> str:
        removed = 0
        async with lock:
            if ctx.flags.dedupe_old_files:
                for db in ctx.pool.dbs:
                    removed += await ctx.files.delete_docs(db, await duplicates(db))
        if removed:
            await ctx.files.bump_counter("duplicates_removed", removed)
        return script.CLEANUP_DONE.format(dupes=removed)

    @app.on_message(filters.private & filters.command("cleanup") & admin)
    async def cleanup_cmd(client, message):
        action = message.command[1].lower() if len(message.command) > 1 else ""
        if action == "preview":
            return await message.reply_text(await preview(), parse_mode=_HTML)
        if action == "run":
            if lock.locked():
                return await message.reply_text(script.CLEANUP_BUSY, parse_mode=_HTML)
            status = await message.reply_text(script.CLEANUP_START, parse_mode=_HTML)

            async def job() -> None:
                try:
                    summary = await run(status)
                except Exception as exc:
                    log.exception("cleanup failed")
                    summary = script.CLEANUP_FAILED.format(error=html.escape(repr(exc)))
                await ctx.sender.call(status.chat.id, status.edit_text, summary, parse_mode=_HTML)
                try:
                    await ctx.sender.call(cfg.log_channel, client.send_message, cfg.log_channel, summary,
                                          parse_mode=_HTML)
                except Exception:
                    pass

            asyncio.create_task(job())
            return
        await message.reply_text(script.CLEANUP_USAGE, parse_mode=_HTML)
