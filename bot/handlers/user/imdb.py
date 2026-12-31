"""/imdb: movie and series info cards from TMDB (+ OMDb for the IMDb rating)."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.format import start_link
from bot.services.media.imdbcard import build_card, telegraph_nodes
from bot.services.search.query import parse_query
from bot.services.search.text import normalize
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


@dataclass
class ImdbState:
    owner: int
    candidates: list[dict]
    title: str = ""


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    last_used: dict[int, float] = {}

    async def send_card(client, chat, user_id: int, cand: dict, others: list[dict], key: str) -> None:
        data = await ctx.tmdb.card(cand["kind"], cand["id"])
        if data is None:
            return await ctx.sender.call(chat.id, client.send_message, chat.id,
                                         script.IMDB_NO_DETAILS, parse_mode=_HTML)
        omdb = await ctx.omdb.rating(data["imdb_id"]) if ctx.omdb.enabled else None
        telegraph_url = None
        if ctx.flags.imdb_plot_mode == "telegraph" and data["overview"]:
            telegraph_url = await ctx.telegraph.page(f"{data['kind']}|{data['id']}", data["title"],
                                                     telegraph_nodes(data, omdb))
        short = telegraph_url is not None
        poster = data["poster"]
        text = build_card(data, omdb, 220 if short else 700, 1000 if poster else 3800)

        rows = []
        first = []
        if data["imdb_id"]:
            first.append(btn(script.BTN_IMDB, url=f"https://www.imdb.com/title/{data['imdb_id']}/"))
        if telegraph_url:
            first.append(btn(script.BTN_READ_FULL, url=telegraph_url))
        if first:
            rows.append(first)
        tokens = parse_query(data["title"])
        if tokens:
            have = await ctx.files.titles_present([normalize(data["title"])])
            if have:
                link_id = await ctx.links.create(tokens, data["title"])
                rows.append([btn(script.BTN_GET_FILES, style="success", url=start_link(ctx.bot_username, "s", link_id))])
            elif ctx.flags.record_requests and ctx.record_request is not None:
                rows.append([btn(script.BTN_NOTIFY, callback_data=f"imq|{key}|{cand['id']}")])
        for i, other in enumerate(others[:3]):
            rows.append([btn(script.BTN_NOT_IT.format(title=other["title"], year=other["year"] or "?")[:60],
                             callback_data=f"im|{key}|{i}")])
        markup = InlineKeyboardMarkup(rows) if rows else None
        try:
            if poster:
                try:
                    sent = await ctx.sender.call(chat.id, client.send_photo, chat.id, poster, caption=text,
                                                 reply_markup=markup, parse_mode=_HTML)
                except Exception:  # TMDB image unreachable: send text only
                    sent = await ctx.sender.call(chat.id, client.send_message, chat.id,
                                                 build_card(data, omdb, 220 if short else 700, 3800),
                                                 reply_markup=markup, parse_mode=_HTML)
            else:
                sent = await ctx.sender.call(chat.id, client.send_message, chat.id, text,
                                             reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            return log.warning("could not send IMDB card: %r", exc)
        delay = int((await ctx.chats.settings(chat.id))["auto_delete"])
        await ctx.scheduler.schedule(chat.id, [sent.id], delay)

    @app.on_message(filters.command("imdb") & (filters.group | filters.private))
    async def imdb_cmd(client, message):
        user, chat = message.from_user, message.chat
        if user is None or user.id in ctx.banned or not ctx.flags.imdb:
            return
        private = chat.type == enums.ChatType.PRIVATE
        if (private and not (ctx.flags.pm_search or ctx.is_admin(user.id))) or (
                not private and chat.id not in ctx.approved):
            return
        if not ctx.tmdb.enabled:
            return await ctx.sender.call(chat.id, message.reply_text, script.IMDB_NEED_KEY)
        args = message.command[1:]
        year = int(args.pop()) if args and args[-1].isdigit() and len(args[-1]) == 4 else None
        title = " ".join(args).strip()
        if not title:
            return await ctx.sender.call(chat.id, message.reply_text, script.IMDB_USAGE,
                                         parse_mode=_HTML)
        now = time.monotonic()
        if now - last_used.get(user.id, -1e9) < 10:
            return
        last_used[user.id] = now
        if len(last_used) > 5000:
            last_used.clear()
        found = await ctx.tmdb.search_candidates(title, year)
        if not found:
            return await ctx.sender.call(chat.id, message.reply_text, script.IMDB_NOTHING, parse_mode=_HTML)
        want = normalize(title)
        best = next((c for c in found if normalize(c["title"]) == want), found[0])
        others = [c for c in found if c is not best]
        key = ctx.searches.put(ImdbState(user.id, others, title))
        await send_card(client, chat, user.id, best, others, key)

    @app.on_callback_query(filters.regex(r"^im\|"))
    async def alternative(client, cq):
        _, key, idx = cq.data.split("|")
        state = ctx.searches.get(key)
        if not isinstance(state, ImdbState) or int(idx) >= len(state.candidates):
            return await cq.answer(script.IMDB_EXPIRED, show_alert=True)
        await cq.answer()
        others = [c for i, c in enumerate(state.candidates) if i != int(idx)]
        new_key = ctx.searches.put(ImdbState(state.owner, others, state.title))
        await send_card(client, cq.message.chat, cq.from_user.id, state.candidates[int(idx)], others, new_key)

    @app.on_callback_query(filters.regex(r"^imq\|"))
    async def notify_me(client, cq):
        _, key, tmdb_id = cq.data.split("|")
        state = ctx.searches.get(key)
        title = state.title if isinstance(state, ImdbState) else ""
        if not title or ctx.record_request is None:
            return await cq.answer(script.IMDB_AGAIN, show_alert=True)
        tokens = parse_query(title)
        if tokens:
            await ctx.record_request(cq.from_user, cq.message.chat, title, tokens)
        await cq.answer(script.NOTIFY_ALRT.format(title=title[:80]), show_alert=True)
