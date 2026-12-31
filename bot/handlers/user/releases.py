"""/releases: recent TMDB releases by type, region, language, genre and period."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup, LinkPreviewOptions

from bot.context import AppContext
from bot.services.chat.format import start_link
from bot.services.media.posttext import build_list
from bot.services.search.query import parse_query
from bot.services.search.text import normalize
from bot.services.chat.ui import btn
from bot.Script import script

_HTML = enums.ParseMode.HTML
_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
LANG_NAMES = {"hi": "Hindi", "ta": "Tamil", "te": "Telugu", "ml": "Malayalam", "kn": "Kannada",
              "en": "English", "ko": "Korean", "ja": "Japanese", "bn": "Bengali", "mr": "Marathi",
              "pa": "Punjabi", "gu": "Gujarati", "es": "Spanish", "fr": "French", "zh": "Chinese"}
PERIODS = {"day": 1, "week": 7, "month": 30}
PERIOD_LABEL = {"day": script.REL_TODAY, "week": script.REL_WEEK, "month": script.REL_MONTH}
PER_PAGE = 10
_CYCLE = ("day", "week", "month")


@dataclass
class ReleaseState:
    owner: int
    kind: str = "movie"            # TMDB kind: movie | tv
    region: str = ""
    language: str = ""
    genre: int = 0
    genre_name: str = ""
    period: str = "week"
    page: int = 1
    picking_genre: bool = False
    rows: list[dict] = field(default_factory=list)


def _next(options: list[str], current: str) -> str:
    return options[(options.index(current) + 1) % len(options)] if current in options else options[0]


async def _entries(ctx: AppContext, rows: list[dict]) -> list[dict]:
    """List lines for TMDB rows: a tick if we have it, else a link that requests it."""
    present = await ctx.files.titles_present(
        [normalize(x) for r in rows for x in (r["title"], r["original"]) if x])
    entries = []
    for r in rows:
        have = normalize(r["title"]) in present or (r["original"] and normalize(r["original"]) in present)
        link_id = await ctx.links.create(parse_query(r["title"]), r["title"])
        entries.append({
            "title": r["title"], "year": r["year"], "mark": "✅ " if have else "➕ ",
            "url": start_link(ctx.bot_username, "s" if have else "n", link_id),
            "languages": [LANG_NAMES[r["lang"]]] if r.get("lang") in LANG_NAMES else []})
    return entries


async def release_post(ctx: AppContext, kind: str, days: int) -> str | None:
    """The scheduled list of new movies ("movie") or series ("tv"), or None if there is none."""
    if not ctx.tmdb.enabled:
        return None
    cfg = ctx.cfg
    today = datetime.now(ZoneInfo(cfg.timezone)).date()
    region = cfg.tmdb_region if cfg.tmdb_region in cfg.release_regions else ""
    data = await ctx.tmdb.discover(kind, (today - timedelta(days=days)).isoformat(), today.isoformat(),
                                   region=region, language="", genre=0, page=1)
    if not data or not data["results"]:
        return None
    period = {1: "day", 7: "week"}.get(days, "month")
    head = script.RELEASES_HEAD.format(
        icon="🎬" if kind == "movie" else "📺",
        kind=script.KIND_MOVIES if kind == "movie" else script.KIND_SERIES,
        filters=f"📅 {PERIOD_LABEL[period]}")
    entries = await _entries(ctx, data["results"][:PER_PAGE])
    return build_list(head, entries) + "\n\n" + script.RELEASES_HAVE_KEY


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    last_used: dict[int, float] = {}
    regions = list(cfg.release_regions) + [""]
    languages = [""] + list(cfg.release_languages)

    async def _render(state: ReleaseState, key: str) -> tuple[str, InlineKeyboardMarkup]:
        if state.picking_genre:
            genres = await ctx.tmdb.genres(state.kind)
            rows, row = [], []
            for name, gid in genres.items():
                row.append(btn(name, callback_data=f"rl|{state.owner}|{key}|gs{gid}"))
                if len(row) == 3:
                    rows.append(row)
                    row = []
            if row:
                rows.append(row)
            rows.append([btn(script.BTN_ANY_GENRE, callback_data=f"rl|{state.owner}|{key}|gs0"),
                         btn(script.BTN_BACK, callback_data=f"rl|{state.owner}|{key}|gb")])
            return script.PICK_GENRE_TXT, InlineKeyboardMarkup(rows)

        tz = ZoneInfo(cfg.timezone)
        today = datetime.now(tz).date()
        since = today - timedelta(days=PERIODS[state.period])
        tmdb_page = (state.page - 1) // 2 + 1
        data = await ctx.tmdb.discover(state.kind, since.isoformat(), today.isoformat(),
                                       region=state.region, language=state.language,
                                       genre=state.genre, page=tmdb_page)
        label = script.KIND_MOVIES if state.kind == "movie" else script.KIND_SERIES
        filters_line = " · ".join(x for x in (
            f"📅 {PERIOD_LABEL[state.period]}",
            f"🌍 {state.region}" if state.region else "",
            f"🗣 {LANG_NAMES.get(state.language, state.language.upper())}" if state.language else "",
            f"🎭 {state.genre_name}" if state.genre else "") if x)
        head = script.RELEASES_HEAD.format(icon="🎬" if state.kind == "movie" else "📺",
                                           kind=label, filters=filters_line)

        if data is None:
            text, state.rows, has_next = head + script.RELEASES_DOWN, [], False
        else:
            offset = (state.page - 1) % 2 * PER_PAGE
            state.rows = data["results"][offset:offset + PER_PAGE]
            has_next = (offset == 0 and len(data["results"]) > PER_PAGE) or (
                offset == PER_PAGE and tmdb_page < data["total_pages"])
            entries = await _entries(ctx, state.rows)
            if not entries:
                text = head + script.RELEASES_NONE
            else:
                text = build_list(head, entries) + "\n\n" + script.RELEASES_HAVE_KEY

        base = f"rl|{state.owner}|{key}|"
        rows: list[list] = []
        rows.append([btn(script.BTN_MOVIES if state.kind == "movie" else script.BTN_SERIES, callback_data=base + "t"),
                     btn(f"📅 {PERIOD_LABEL[state.period]}", callback_data=base + "p")])
        rows.append([btn(f"🌍 {state.region or script.BTN_ANY}", callback_data=base + "r"),
                     btn(f"🗣 {LANG_NAMES.get(state.language, state.language.upper()) if state.language else script.BTN_ANY}",
                         callback_data=base + "l"),
                     btn(f"🎭 {state.genre_name or script.BTN_ANY}", callback_data=base + "g")])
        nav = []
        if state.page > 1:
            nav.append(btn(script.BTN_PREV, callback_data=base + "b"))
        nav.append(btn(script.BTN_PAGE.format(page=state.page), callback_data="noop"))
        if has_next:
            nav.append(btn(script.BTN_NEXT, callback_data=base + "n"))
        rows.append(nav)
        rows.append([btn(script.BTN_CLOSE, style="danger", callback_data=f"close|{state.owner}")])
        return text, InlineKeyboardMarkup(rows)

    async def _parse_args(args: list[str], state: ReleaseState) -> None:
        genre_words: list[str] = []
        by_name = {v.lower(): k for k, v in LANG_NAMES.items()}
        for a in (x.lower() for x in args):
            if a in ("series", "tv", "show", "shows"):
                state.kind = "tv"
            elif a in ("movie", "movies", "film"):
                state.kind = "movie"
            elif a in PERIODS:
                state.period = a
            elif a in ("daily", "weekly", "monthly"):
                state.period = {"daily": "day", "weekly": "week", "monthly": "month"}[a]
            elif a in by_name and by_name[a] in cfg.release_languages:
                state.language = by_name[a]
            elif a.upper() in cfg.release_regions:
                state.region = a.upper()
            elif a == "any":
                state.region = ""
            else:
                genre_words.append(a)
        if genre_words:
            wanted = " ".join(genre_words)
            for name, gid in (await ctx.tmdb.genres(state.kind)).items():
                if name.lower().startswith(wanted):
                    state.genre, state.genre_name = gid, name
                    break

    @app.on_message(filters.command("releases") & (filters.group | filters.private))
    async def releases_cmd(client, message):
        user, chat = message.from_user, message.chat
        if user is None or user.id in ctx.banned:
            return
        private = chat.type == enums.ChatType.PRIVATE
        if private and not (ctx.flags.pm_search or ctx.is_admin(user.id)):
            return
        if not private and chat.id not in ctx.approved:
            return
        if not ctx.tmdb.enabled:
            return await ctx.sender.call(chat.id, message.reply_text, script.RELEASES_NEED_KEY)
        now = time.monotonic()
        if now - last_used.get(chat.id, -1e9) < cfg.releases_cooldown_seconds:
            return
        last_used[chat.id] = now
        if len(last_used) > 5000:
            last_used.clear()
        default_region = cfg.tmdb_region if cfg.tmdb_region in regions else regions[0]
        state = ReleaseState(owner=user.id, region=default_region)
        await _parse_args(message.command[1:], state)
        key = ctx.searches.put(state)
        text, markup = await _render(state, key)
        sent = await ctx.sender.call(chat.id, message.reply_text, text, reply_markup=markup,
                                     parse_mode=_HTML, link_preview_options=_NO_PREVIEW)
        settings = await ctx.chats.settings(chat.id)
        delay = 0 if (private and not ctx.flags.pm_auto_delete) else int(settings["auto_delete"])
        await ctx.scheduler.schedule(chat.id, [sent.id, message.id], delay)

    @app.on_callback_query(filters.regex(r"^rl\|"))
    async def releases_cb(client, cq):
        _, owner, key, action = cq.data.split("|")
        if int(owner) not in (0, cq.from_user.id) and not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.RELEASES_NOT_YOURS, show_alert=True)
        state = ctx.searches.get(key)
        if not isinstance(state, ReleaseState):
            return await cq.answer(script.RELEASES_EXPIRED, show_alert=True)

        if action == "t":
            state.kind = "tv" if state.kind == "movie" else "movie"
            state.genre, state.genre_name, state.page = 0, "", 1
        elif action == "p":
            state.period, state.page = _next(list(_CYCLE), state.period), 1
        elif action == "r":
            state.region, state.page = _next(regions, state.region), 1
        elif action == "l":
            state.language, state.page = _next(languages, state.language), 1
        elif action == "g":
            state.picking_genre = True
        elif action == "gb":
            state.picking_genre = False
        elif action.startswith("gs"):
            gid = int(action[2:])
            names = {v: k for k, v in (await ctx.tmdb.genres(state.kind)).items()}
            state.genre, state.genre_name = gid, names.get(gid, "") if gid else ""
            state.picking_genre, state.page = False, 1
        elif action == "n":
            state.page += 1
        elif action == "b":
            state.page = max(state.page - 1, 1)
        text, markup = await _render(state, key)
        try:
            await ctx.sender.edit(cq.message.chat.id, cq.message.edit_text, text, reply_markup=markup,
                                  parse_mode=_HTML, link_preview_options=_NO_PREVIEW)
        except Exception:  # e.g. message not modified
            pass
        await cq.answer()
