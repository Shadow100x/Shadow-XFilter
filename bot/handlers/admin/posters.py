"""Admin commands to fix or choose posters per title."""
from __future__ import annotations

import html

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.search.text import normalize
from bot.services.chat.ui import btn
from bot.Script import script

_HTML = enums.ParseMode.HTML


def _title_year(args: list[str]) -> tuple[str, int | None]:
    year = None
    if args and args[-1].isdigit() and len(args[-1]) == 4:
        year = int(args.pop())
    return " ".join(args), year


def _photo_id(message) -> str | None:
    for m in (message, message.reply_to_message):
        if m is not None and m.photo is not None:
            return m.photo.file_id
    return None


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))
    repo = ctx.posters_repo

    async def _parse(message, cmd: str, extra: str = ""):
        title, year = _title_year(message.command[1:])
        if not normalize(title):
            await message.reply_text(script.POSTER_USAGE.format(cmd=cmd, extra=extra), parse_mode=_HTML)
            return None
        return title, normalize(title), year

    @app.on_message(filters.private & filters.command("setposter") & admin)
    async def setposter(client, message):
        parsed = await _parse(message, "setposter", script.SETPOSTER_EXTRA)
        if not parsed:
            return
        photo = _photo_id(message)
        if not photo:
            return await message.reply_text(script.POSTER_NEED_PHOTO)
        title, norm, year = parsed
        await repo.set_photo(norm, year, title, photo)
        shown = html.escape(title) + (f" ({year})" if year else "")
        await message.reply_text(script.POSTER_SAVED.format(title=shown), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("noposter") & admin)
    async def noposter(client, message):
        parsed = await _parse(message, "noposter", script.NOPOSTER_EXTRA)
        if parsed:
            title, norm, year = parsed
            await repo.set_blocked(norm, year, title)
            await message.reply_text(script.POSTER_BLOCKED)

    @app.on_message(filters.private & filters.command("delposter") & admin)
    async def delposter(client, message):
        parsed = await _parse(message, "delposter", script.DELPOSTER_EXTRA)
        if parsed:
            _, norm, year = parsed
            await message.reply_text(script.POSTER_REMOVED if await repo.delete(norm, year)
                                     else script.POSTER_NO_OVERRIDE)

    @app.on_message(filters.private & filters.command("setdefaultposter") & admin)
    async def setdefault(client, message):
        photo = _photo_id(message)
        if not photo:
            return await message.reply_text(script.DEFAULT_POSTER_USAGE)
        await repo.set_default_poster(photo)
        await message.reply_text(script.DEFAULT_POSTER_SAVED)

    @app.on_message(filters.private & filters.command("tmdb") & admin)
    async def tmdb_cmd(client, message):
        if not ctx.tmdb.enabled:
            return await message.reply_text(script.TMDB_NO_KEY)
        parsed = await _parse(message, "tmdb", script.TMDB_EXTRA)
        if not parsed:
            return
        title, norm, year = parsed
        candidates = await ctx.tmdb.search_candidates(title, year)
        if not candidates:
            return await message.reply_text(script.TMDB_NOTHING)
        key = ctx.searches.put({"title": title, "norm": norm, "year": year, "candidates": candidates})
        rows = [[btn(f"{'🎬' if c['kind'] == 'movie' else '📺'} {c['title']} ({c['year'] or '?'})"[:60],
                     callback_data=f"tm|{key}|{i}")] for i, c in enumerate(candidates[:8])]
        await message.reply_text(script.TMDB_PICK.format(title=html.escape(title)),
                                 reply_markup=InlineKeyboardMarkup(rows), parse_mode=_HTML)

    @app.on_callback_query(filters.regex(r"^tm\|"))
    async def tmdb_pick(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        _, key, idx = cq.data.split("|")
        state = ctx.searches.get(key)
        if not isinstance(state, dict) or int(idx) >= len(state["candidates"]):
            return await cq.answer(script.TMDB_EXPIRED, show_alert=True)
        c = state["candidates"][int(idx)]
        await repo.set_tmdb(state["norm"], state["year"], state["title"], c["id"], c["kind"])
        await cq.message.edit_text(
            script.TMDB_SAVED.format(title=html.escape(state["title"]), picked=html.escape(c["title"]),
                                     year=c["year"] or "?"),
            parse_mode=_HTML)
        await cq.answer(script.SAVED_ALRT)
