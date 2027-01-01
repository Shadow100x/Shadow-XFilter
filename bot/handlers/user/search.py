"""Search in approved groups and in PM: results, selectors, pagination, Send All."""
from __future__ import annotations

import asyncio
import difflib
import html
import logging
import re
import time
from collections import Counter
from dataclasses import dataclass, field

from pyrogram import enums, filters
from pyrogram.errors import MessageNotModified
from pyrogram.types import InlineKeyboardMarkup, LinkPreviewOptions

from bot.context import AppContext
from bot.services.chat.newuser import log_new_user
from bot.services.chat.format import (
    deep_link,
    display_name,
    fmt_duration,
    fmt_runtime,
    mention,
    page_count,
    human_size,
    results_caption,
    truncate,
)
from bot.services.media.posttext import _QUALITY_ORDER as QUALITY_ORDER
from bot.services.search.query import apply_alias, exact_titles, parse_query, title_words
from bot.services.chat.ui import btn
from bot.services.chat.fonts import styled
from bot.services.search import imdb
from bot.handlers.user.delivery import deliver
from bot.Script import script

log = logging.getLogger(__name__)
_URL = re.compile(r"https?://|www\.|t\.me/", re.I)
_HTML = enums.ParseMode.HTML
_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
_MAX_QUERY_LEN = 100
_MISS_DELETE_CAP = 300      # long enough to read the request guide
_SEND_ALL_MAX = 10
_SEND_ALL_COOLDOWN = 30
FIELDS = {"q": "quality", "l": "language", "s": "season", "e": "episode", "y": "year"}
LABELS = script.FILTER_LABELS


@dataclass
class SearchState:
    query: str
    tokens: list[str]
    owner: int
    filt: dict = field(default_factory=dict)
    picker: str | None = None
    ids: list[str] = field(default_factory=list)
    card_ready: bool = False
    photo: str | None = None
    meta: dict | None = None
    headline: str = ""
    facts: list[str] = field(default_factory=list)
    requester: str = ""
    seconds: str = ""


@dataclass
class SuggestState:
    query: str
    owner: int
    titles: list[str]
    extra: list[str] = field(default_factory=list)     # year, language ... kept from the query


@dataclass
class MissState:
    query: str
    owner: int


def _value_label(code: str, value) -> str:
    if code == "q":
        return "4K" if value == "4k" else str(value)
    if code == "l":
        return str(value).title()
    return {"s": script.SEASON_N, "e": script.EPISODE_N}.get(code, "{value}").format(value=value)


def _short_label(code: str, value) -> str:
    return str(value) if code in "sey" else _value_label(code, value)


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    send_all_last: dict[int, float] = {}

    def _delay(settings: dict, private: bool) -> int:
        if private and not ctx.flags.pm_auto_delete:
            return 0
        return int(settings["auto_delete"])

    async def _find(state: SearchState, offset: int):
        return await ctx.files.search(state.tokens, offset, cfg.max_results,
                                      filt=state.filt,
                                      exact=exact_titles(state.tokens))

    async def _card(state: SearchState, files: list[dict]) -> None:
        """Poster, headline and facts for the title these results are mostly about."""
        if state.card_ready or not files:
            return
        state.card_ready = True
        counts = Counter(f["title_norm"] for f in files)
        exact = next((n for n in exact_titles(state.tokens) if n in counts), None)
        norm = exact or counts.most_common(1)[0][0]
        doc = next(f for f in files if f["title_norm"] == norm)
        year = doc.get("year")
        try:
            state.photo, state.meta = await ctx.posters.for_title(
                doc["title"], norm, year, bool(doc.get("is_series")))
        except Exception:  # a card without poster is still a good card
            log.exception("poster lookup failed")
        meta = state.meta or {}
        year = meta.get("year") or year
        state.headline = f"{meta.get('title') or doc['title']}" + (f" ({year})" if year else "")
        facts = []
        if meta.get("rating"):
            facts.append(script.CARD_RATING.format(value=f"{meta['rating']}/10"))
        if meta.get("genres"):
            genre = ", ".join(meta["genres"][:3])
            if fmt_runtime(meta.get("runtime")):
                genre += " | " + fmt_runtime(meta["runtime"])
            facts.append(script.CARD_GENRE.format(value=html.escape(genre)))
        langs = []
        for f in files:
            for lang in f.get("languages") or []:
                if lang not in langs:
                    langs.append(lang)
        if langs:
            facts.append(script.CARD_AUDIO.format(value=", ".join(x.title() for x in langs[:5])))
        if meta.get("providers"):
            facts.append(script.CARD_OTT.format(value=html.escape(", ".join(meta["providers"][:3]))))
        state.facts = facts

    async def _render(state: SearchState, key: str, files: list[dict], total: int,
                      offset: int, settings: dict, private: bool):
        await _card(state, files)
        per = cfg.max_results
        page, pages = offset // per + 1, page_count(total, per)
        state.ids = [f["_id"] for f in files]
        active = " | ".join(_value_label(c, state.filt[f]) for c, f in FIELDS.items() if f in state.filt)
        layout = ("buttons" if settings["button_mode"] else
                  "links" if settings["link_results"] else "numbers")
        if files:
            text = results_caption(state.headline or truncate(state.query, 60), state.facts,
                                   files, active=active, font=settings["font"], start=offset + 1,
                                   limit=1000 if state.photo else 4000,
                                   link=deep_link(ctx.bot_username, "") if layout == "links" else "",
                                   show_rows=layout != "buttons", footer=[
                                       script.CARD_SHOWN_IN.format(seconds=state.seconds) if state.seconds else "",
                                       script.CARD_REQ_BY.format(mention=state.requester) if state.requester else ""])
        else:
            text = script.NO_FILTER_MATCH.format(query=html.escape(truncate(state.query, 60)))
            if active:
                text += f"\n🔎 {html.escape(active)}"
        rows: list[list] = []
        numbers = []
        for i, f in enumerate(files, offset + 1):
            if layout == "links":                     # the file names themselves are the links
                break
            label = (styled(f"[{human_size(f['file_size'])}] {display_name(f['file_name'], 50)}",
                            settings["font"]) if layout == "buttons" else str(i))
            numbers.append(btn(label, callback_data=f"fl|{f['_id']}") if private
                           else btn(label, url=deep_link(ctx.bot_username, f["_id"])))
        width = 1 if layout == "buttons" else 5
        rows += [numbers[i:i + width] for i in range(0, len(numbers), width)]
        base = f"|{state.owner}|{key}"
        actions = []
        if ctx.flags.premium and state.owner and not await ctx.premium.is_active(state.owner):
            actions.append(btn(script.BTN_REMOVE_ADS, style="primary", callback_data="pm|plans"))
        if ctx.flags.send_all and files:
            actions.append(btn(script.BTN_SEND_ALL, style="success", callback_data=f"sa{base}"))
        if actions:
            rows.append(actions)
        codes = ["q", "l"]
        if state.filt.get("season") is not None or any(f.get("is_series") for f in files):
            codes.append("s")
        if state.filt.get("season") is not None:
            codes.append("e")
        if "year" in state.filt or len({f.get("year") for f in files if f.get("year")}) > 1:
            codes.append("y")
        sel = [btn(f"{LABELS[c]}: {_short_label(c, state.filt[FIELDS[c]])}" if FIELDS[c] in state.filt
                   else LABELS[c], callback_data=f"fx{base}|{c}") for c in codes]
        rows += [sel[i:i + 3] for i in range(0, len(sel), 3)]
        if pages > 1:
            nav = []
            if offset > 0:
                nav.append(btn(script.BTN_PREV, callback_data=f"pg{base}|{max(offset - per, 0)}"))
            nav.append(btn(f"{script.BTN_PAGE.format(page=page)}/{pages}", callback_data="noop"))
            if offset + per < total:
                nav.append(btn(script.BTN_NEXT, callback_data=f"pg{base}|{offset + per}"))
            rows.append(nav)
        rows.append([btn(script.BTN_CLOSE, style="danger", callback_data=f"close|{state.owner}")])
        return text, InlineKeyboardMarkup(rows)

    async def _picker(state: SearchState, key: str):
        """Options for the open selector, or None when there is nothing to choose."""
        code = state.picker
        values = await ctx.files.facets(state.tokens, FIELDS[code], state.filt)
        if not values:
            return None
        if code == "q":
            values.sort(key=lambda v: QUALITY_ORDER.get(v, 99))
        elif code == "y":
            values.sort(reverse=True)
        else:
            values.sort()
        base = f"|{state.owner}|{key}"
        buttons = [btn(_value_label(code, v), callback_data=f"fv{base}|{code}|{v}") for v in values[:30]]
        rows = [buttons[i:i + 3] for i in range(0, len(buttons), 3)]
        rows.append([btn(script.BTN_ANY, callback_data=f"fv{base}|{code}|any"),
                     btn(script.BTN_BACK, callback_data=f"fb{base}")])
        return script.PICKER_TXT.format(label=LABELS[code]), InlineKeyboardMarkup(rows)

    async def _reply(message, text: str, markup=None):
        return await ctx.sender.call(
            message.chat.id, message.reply_text, text, reply_markup=markup,
            parse_mode=_HTML, link_preview_options=_NO_PREVIEW)

    async def _send_card(chat_id: int, text: str, markup, photo: str | None, reply_to=None):
        """Poster + caption when we have a poster, plain text otherwise."""
        kwargs = {"reply_to_message_id": reply_to} if reply_to else {}
        if photo:
            try:
                return await ctx.sender.call(chat_id, app.send_photo, chat_id,
                                             await ctx.posters.prepare(photo), caption=text,
                                             reply_markup=markup, parse_mode=_HTML, **kwargs)
            except Exception as exc:  # dead image link: fall back to text
                log.info("poster send failed (%r); sending text", exc)
        return await ctx.sender.call(chat_id, app.send_message, chat_id, text, reply_markup=markup,
                                     parse_mode=_HTML, link_preview_options=_NO_PREVIEW, **kwargs)

    async def _edit(message, text: str, markup) -> None:
        if message.photo:
            await ctx.sender.edit(message.chat.id, message.edit_caption, text,
                                  reply_markup=markup, parse_mode=_HTML)
        else:
            await ctx.sender.edit(message.chat.id, message.edit_text, text, reply_markup=markup,
                                  parse_mode=_HTML, link_preview_options=_NO_PREVIEW)

    def _react(message) -> None:
        async def go():
            try:
                await message.react("👀")
            except Exception:  # reactions may be disabled in the chat
                pass
        asyncio.create_task(go())

    def _miss_markup(owner: int, key: str, suggestions: list[str] | None = None, skey: str = ""):
        rows = [[btn(truncate(t, 55), callback_data=f"sg|{owner}|{skey}|{i}")]
                for i, t in enumerate(suggestions or [])]
        rows.append([btn(script.BTN_REQUEST, style="primary", callback_data=f"rq|{owner}|{key}"),
                     btn(script.BTN_CLOSE, style="danger", callback_data=f"close|{owner}")])
        return InlineKeyboardMarkup(rows)

    async def _handle_miss(message, query_text: str, tokens: list[str],
                           settings: dict, private: bool, status=None) -> None:
        owner = message.from_user.id if message.from_user else 0
        if status is not None:
            try:
                await status.edit_text(script.AI_CHECKING_TXT, parse_mode=_HTML)
            except Exception:
                pass
        for hook in ctx.failed_search_hooks:      # record the request before anything else
            try:
                await hook(message, query_text, tokens)
            except Exception:
                log.exception("failed-search hook crashed")
        words = title_words(tokens)
        titles = await imdb.suggestions(query_text, ctx.tmdb)
        titles = titles or await ctx.titles.suggest(" ".join(words))
        mkey = ctx.searches.put(MissState(query_text, owner))
        if titles:
            skey = ctx.searches.put(SuggestState(
                query_text, owner, titles, [t for t in tokens if t not in words]))
            text = script.SPELLING_ERROR_TXT
            markup = _miss_markup(owner, mkey, titles, skey)
        else:
            text = script.NOT_FOUND_TXT
            markup = _miss_markup(owner, mkey)
        if status is not None:
            try:
                await status.edit_text(text, reply_markup=markup, parse_mode=_HTML,
                                       link_preview_options=_NO_PREVIEW)
                sent = status
            except Exception:
                sent = await _reply(message, text, markup)
        else:
            sent = await _reply(message, text, markup)
        delay = min(_delay(settings, private), _MISS_DELETE_CAP)
        await ctx.scheduler.schedule(message.chat.id, [sent.id, message.id], delay)

    async def _search(message, private: bool) -> None:
        user = message.from_user
        text = (message.text or "").strip()
        if user is None or len(text) > _MAX_QUERY_LEN or _URL.search(text):
            return
        tokens = apply_alias(parse_query(text), ctx.aliases)
        if not tokens:
            return
        _react(message)
        started = time.monotonic()
        status = None
        try:
            status = await _reply(message, script.SEARCHING_TXT.format(query=html.escape(truncate(text, 60))))
        except Exception:
            log.exception("could not send the searching message")
        settings = await ctx.chats.settings(message.chat.id)
        state = SearchState(text, tokens, user.id)
        files, total = await _find(state, 0)
        if not files:
            return await _handle_miss(message, text, tokens, settings, private, status)
        state.requester = mention(user.id, user.first_name)
        await _card(state, files)
        state.seconds = f"{time.monotonic() - started:.2f}"
        key = ctx.searches.put(state)
        body, markup = await _render(state, key, files, total, 0, settings, private)
        sent = await _send_card(message.chat.id, body, markup, state.photo, reply_to=message.id)
        ids = [sent.id, message.id]
        if status is not None:
            try:
                await status.delete()
            except Exception:
                ids.append(status.id)
        await ctx.scheduler.schedule(message.chat.id, ids, _delay(settings, private))

    @app.on_message(filters.group & filters.text & filters.incoming
                    & ~filters.regex(r"^/") & ~filters.bot)
    async def group_search(client, message):
        user = message.from_user
        if user is None or user.id in ctx.banned or message.chat.id not in ctx.approved:
            return
        if ctx.flags.filters_on and ctx.try_filter is not None and await ctx.try_filter(client, message):
            return
        settings = await ctx.chats.settings(message.chat.id)
        if settings["auto_filter"]:
            await _search(message, private=False)

    @app.on_message(filters.private & filters.text & filters.incoming & ~filters.regex(r"^/"))
    async def private_search(client, message):
        user = message.from_user
        if user is None or user.id in ctx.banned:
            return
        if not (ctx.flags.pm_search or ctx.is_admin(user.id)):
            link = ctx.cfg.group_url or ctx.cfg.support_url
            if not link:
                return await _reply(message, script.PM_SEARCH_OFF_SHORT)
            return await _reply(message, script.PM_SEARCH_DISABLED_TXT.format(name=html.escape(user.first_name or "")),
                                InlineKeyboardMarkup([[btn(script.BTN_REQUEST_HERE, url=link)]]))
        if await ctx.users.add(user.id, user.first_name or ""):
            await log_new_user(ctx, client, user)
        await _search(message, private=True)

    async def _owner_ok(cq, owner: int) -> bool:
        if owner in (0, cq.from_user.id) or ctx.is_admin(cq.from_user.id):
            return True
        await cq.answer(script.ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        return False

    async def _show(cq, state: SearchState, offset: int, key: str | None = None) -> bool:
        chat_id = cq.message.chat.id
        private = cq.message.chat.type == enums.ChatType.PRIVATE
        key = key or ctx.searches.put(state)
        if state.picker:
            view = await _picker(state, key)
            if view is None:
                state.picker = None
                return False
            text, markup = view
        else:
            files, total = await _find(state, offset)
            if not files and not state.filt:
                return False
            settings = await ctx.chats.settings(chat_id)
            text, markup = await _render(state, key, files, total, offset, settings, private)
        try:
            if state.photo and not state.picker and not cq.message.photo:
                # a text message (e.g. the suggestion list) becomes a poster card
                sent = await _send_card(chat_id, text, markup, state.photo)
                try:
                    await cq.message.delete()
                except Exception:
                    pass
                settings = await ctx.chats.settings(chat_id)
                await ctx.scheduler.schedule(chat_id, [sent.id], _delay(settings, private))
            else:
                await _edit(cq.message, text, markup)
        except MessageNotModified:
            pass
        return True

    @app.on_callback_query(filters.regex(r"^pg\|"))
    async def paginate(client, cq):
        _, owner, key, offset = cq.data.split("|")
        if not await _owner_ok(cq, int(owner)):
            return
        state = ctx.searches.get(key)
        if not isinstance(state, SearchState):
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        state.picker = None
        if not await _show(cq, state, max(int(offset), 0), key):
            return await cq.answer(script.NO_MORE_ALRT, show_alert=True)
        await cq.answer()

    @app.on_callback_query(filters.regex(r"^f[xvb]\|"))
    async def selector(client, cq):
        parts = cq.data.split("|")
        kind, owner, key = parts[0], parts[1], parts[2]
        if not await _owner_ok(cq, int(owner)):
            return
        state = ctx.searches.get(key)
        if not isinstance(state, SearchState):
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        if kind == "fx":
            state.picker = parts[3]
        elif kind == "fb":
            state.picker = None
        else:
            name = FIELDS[parts[3]]
            if parts[4] == "any":
                state.filt.pop(name, None)
            else:
                state.filt[name] = parts[4] if name in ("quality", "language") else int(parts[4])
            if name == "season":
                state.filt.pop("episode", None)
            state.picker = None
        if not await _show(cq, state, 0, key):
            return await cq.answer(script.NOTHING_TO_PICK_ALRT, show_alert=True)
        await cq.answer()

    @app.on_callback_query(filters.regex(r"^sa\|"))
    async def send_all(client, cq):
        _, owner, key = cq.data.split("|")
        if not await _owner_ok(cq, int(owner)):
            return
        user_id = cq.from_user.id
        state = ctx.searches.get(key)
        if not ctx.flags.send_all or user_id in ctx.banned:
            return await cq.answer(script.NOT_AVAILABLE_ALRT, show_alert=True)
        if not isinstance(state, SearchState) or not state.ids:
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        now = time.monotonic()
        if now - send_all_last.get(user_id, -1e9) < _SEND_ALL_COOLDOWN:
            return await cq.answer(script.SEND_ALL_WAIT_ALRT, show_alert=True)
        if not await ctx.users.is_started(user_id):
            return await cq.answer(script.START_FIRST_ALRT.format(username=ctx.bot_username), show_alert=True)
        ids = state.ids[:_SEND_ALL_MAX]
        if ctx.gate is not None and not await ctx.gate(client, user_id, ids[0]):
            return await cq.answer(script.CHECK_PM_ALRT, show_alert=True)
        send_all_last[user_id] = now
        if len(send_all_last) > 5000:
            send_all_last.clear()
        await cq.answer(script.SENDING_ALL_ALRT.format(count=len(ids)))
        sent_ids = []
        for uid in ids:
            sent = await deliver(ctx, client, user_id, uid, skip_gate=True, announce=False)
            if sent is not None:
                sent_ids.append(sent.id)
        delay = ctx.cfg.auto_delete_seconds if ctx.flags.pm_auto_delete else 0
        if sent_ids and delay > 0:
            notice = await ctx.sender.call(
                user_id, client.send_message, user_id,
                script.DEL_MSG.format(duration=fmt_duration(delay)), parse_mode=_HTML)
            await ctx.scheduler.schedule(user_id, sent_ids + [notice.id], delay)

    @app.on_callback_query(filters.regex(r"^sg\|"))
    async def suggestion(client, cq):
        _, owner, key, idx = cq.data.split("|")
        if not await _owner_ok(cq, int(owner)):
            return
        state = ctx.searches.get(key)
        if not isinstance(state, SuggestState) or int(idx) >= len(state.titles):
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        title = state.titles[int(idx)]
        new = SearchState(title, list(dict.fromkeys(apply_alias(parse_query(title), ctx.aliases)
                                                    + state.extra)), state.owner,
                          requester=mention(cq.from_user.id, cq.from_user.first_name))
        if not new.tokens or not await _show(cq, new, 0):
            return await cq.answer(script.TITLE_UNAVAILABLE_ALRT, show_alert=True)
        # a picked spelling correction answers the typo; a different title stays requested
        typed = " ".join(title_words(parse_query(state.query)))
        if difflib.SequenceMatcher(None, typed, " ".join(parse_query(title))).ratio() >= 0.75:
            await ctx.requests.resolve(state.owner, apply_alias(parse_query(state.query), ctx.aliases))
        await cq.answer()

    @app.on_callback_query(filters.regex(r"^fl\|"))
    async def send_file(client, cq):
        if cq.from_user.id in ctx.banned:
            return await cq.answer(script.BANNED_ALRT, show_alert=True)
        await cq.answer(script.SENDING_ALRT)
        await deliver(ctx, client, cq.from_user.id, cq.data.split("|", 1)[1])

    @app.on_callback_query(filters.regex(r"^close\|"))
    async def close(client, cq):
        if not await _owner_ok(cq, int(cq.data.split("|")[1])):
            return
        try:
            await cq.message.delete()
        except Exception:
            await cq.answer()

    async def title_results(client, user_id: int, query: str, tokens: list[str]) -> None:
        """Open a title's results in PM (used by "Get Files" deep links)."""
        state = SearchState(query, tokens, user_id)
        files, total = await _find(state, 0)
        if not files:
            await ctx.sender.call(user_id, client.send_message, user_id,
                                  script.FILES_UNAVAILABLE, parse_mode=_HTML)
            return
        settings = await ctx.chats.settings(user_id)
        key = ctx.searches.put(state)
        body, markup = await _render(state, key, files, total, 0, settings, True)
        sent = await _send_card(user_id, body, markup, state.photo)
        await ctx.scheduler.schedule(user_id, [sent.id], _delay(settings, True))

    ctx.title_results = title_results

    @app.on_callback_query(filters.regex(r"^noop$"))
    async def noop(client, cq):
        await cq.answer()

    # ------------------------------------------------------------------ requests
    def _query_of(state) -> str | None:
        return state.query if isinstance(state, (MissState, SuggestState)) else None

    def _guide_markup(owner: int, key: str) -> InlineKeyboardMarkup:
        """The two buttons under the how-to-request guide."""
        return InlineKeyboardMarkup([
            [btn(script.BTN_SUBMIT_REQUEST, style="success", callback_data=f"rg|{owner}|{key}")],
            [btn(script.BTN_CONTACT_ADMIN, url=cfg.owner_url)]])

    def _guide_text(query: str | None) -> str:
        extra = (script.REQUEST_GUIDE_QUERY.format(query=html.escape(truncate(query, 80))) if query
                 else script.REQUEST_GUIDE_EMPTY)
        return script.REQUEST_GUIDE.format(extra=extra)

    @app.on_callback_query(filters.regex(r"^rq\|"))
    async def request_guide(client, cq):
        _, owner, key = cq.data.split("|")
        if not await _owner_ok(cq, int(owner)):
            return
        query = _query_of(ctx.searches.get(key))
        if not query:
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        await _edit(cq.message, _guide_text(query), _guide_markup(int(owner), key))
        await cq.answer()

    @app.on_callback_query(filters.regex(r"^rg\|"))
    async def request_send(client, cq):
        _, owner, key = cq.data.split("|")
        if not await _owner_ok(cq, int(owner)):
            return
        if key == "-":
            return await cq.answer(script.REQUEST_FORMAT_ALRT, show_alert=True)
        query = _query_of(ctx.searches.get(key))
        if not query:
            return await cq.answer(script.OLD_ALRT_TXT.format(name=cq.from_user.first_name or ""), show_alert=True)
        tokens = apply_alias(parse_query(query), ctx.aliases)
        if not tokens or ctx.record_request is None or not ctx.flags.record_requests:
            return await cq.answer(script.REQUESTS_OFF_ALRT, show_alert=True)
        await ctx.record_request(cq.from_user, cq.message.chat, query, tokens, explicit=True)
        await _edit(cq.message, script.REQUEST_SENT_TXT.format(query=html.escape(truncate(query, 80))),
                    InlineKeyboardMarkup([[btn(script.BTN_CLOSE, style="danger",
                                               callback_data=f"close|{cq.from_user.id}")]]))
        await cq.answer(script.REQUEST_SENT_ALRT)

    @app.on_message(filters.command("request") & (filters.private | filters.group) & ~filters.bot)
    async def request_cmd(client, message):
        user = message.from_user
        if user is None or user.id in ctx.banned:
            return
        if message.chat.type != enums.ChatType.PRIVATE and message.chat.id not in ctx.approved:
            return
        query = " ".join(message.command[1:]).strip()[:_MAX_QUERY_LEN]
        key = ctx.searches.put(MissState(query, user.id)) if query else "-"
        await _reply(message, _guide_text(query), _guide_markup(user.id, key))
