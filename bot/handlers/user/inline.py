"""Inline search: `@bot title` in any chat. Results open the bot, so access checks still apply."""
from __future__ import annotations

import html

from pyrogram import enums
from pyrogram.types import (InlineKeyboardMarkup, InlineQueryResultArticle,
                            InputTextMessageContent)

from bot.context import AppContext
from bot.services.chat.format import deep_link, human_size, truncate
from bot.services.search.query import apply_alias, exact_titles, parse_query
from bot.services.chat.ui import btn
from bot.Script import script

_PAGE = 20


def register(app, ctx: AppContext) -> None:
    @app.on_inline_query()
    async def inline(client, query):
        user = query.from_user
        blocked = (not ctx.flags.inline_search or user.id in ctx.banned
                   or (ctx.flags.maintenance and not ctx.is_admin(user.id)))
        tokens = [] if blocked else apply_alias(parse_query(query.query), ctx.aliases)
        if not tokens:
            return await query.answer([], cache_time=5)
        offset = int(query.offset) if (query.offset or "").isdigit() else 0
        files, total = await ctx.files.search(tokens, offset, _PAGE,
                                                   exact=exact_titles(tokens))
        results = []
        for f in files:
            details = " · ".join(x for x in (human_size(f["file_size"]),
                                             "4K" if f.get("quality") == "4k" else f.get("quality"),
                                             ", ".join(x.title() for x in f.get("languages") or [])) if x)
            results.append(InlineQueryResultArticle(
                title=truncate(f["file_name"], 60), description=details, id=f["_id"][:64],
                input_message_content=InputTextMessageContent(
                    script.INLINE_FILE_TXT.format(file_name=html.escape(truncate(f["file_name"], 120)),
                                                  size=human_size(f["file_size"])),
                    parse_mode=enums.ParseMode.HTML),
                reply_markup=InlineKeyboardMarkup([[btn(script.BTN_GET_FILE_INLINE, style="success",
                                                        url=deep_link(ctx.bot_username, f["_id"]))]])))
        await query.answer(results, cache_time=30, is_personal=False,
                           next_offset=str(offset + _PAGE) if offset + _PAGE < total else "")
