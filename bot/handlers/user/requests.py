"""Failed-request tracking, "now available" notifications, /requests and /alias."""
from __future__ import annotations

import asyncio
import html
import logging
from collections import defaultdict
from datetime import datetime, timezone

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.search.query import parse_query
from bot.services.chat.ui import btn
from bot.services.chat.format import mention as _mention, page_count, start_link
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_BLOCKED = {"UserIsBlocked", "InputUserDeactivated", "UserDeactivated", "UserDeactivatedBan"}
_MENTIONS_PER_MESSAGE = 15
_PER_PAGE = 8
# ordinary group talk: kept off the request channel
_CHATTER = frozenset("hi hii hello hey bro sir thanks thank you ok okay good morning night "
                     "evening yes no admin bot".split())


def _ago(when: datetime | None) -> str:
    if when is None:
        return "N/A"
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    seconds = int((datetime.now(timezone.utc) - when).total_seconds())
    if seconds < 3600:
        return f"{max(seconds // 60, 1)}m ago"
    return f"{seconds // 3600}h ago" if seconds < 86400 else f"{seconds // 86400}d ago"


class RequestNotifier:
    """Tells users when a title they searched for (and did not find) is indexed."""

    def __init__(self, ctx: AppContext, client) -> None:
        self.ctx, self.client = ctx, client
        self._queue: asyncio.Queue = asyncio.Queue(maxsize=2000)

    def enqueue(self, doc: dict) -> None:
        if not self.ctx.flags.notify_requests:
            return
        try:
            self._queue.put_nowait(doc)
        except asyncio.QueueFull:
            log.warning("notifier queue full; dropping %s", doc.get("title"))

    async def run(self) -> None:
        while True:
            doc = await self._queue.get()
            try:
                await self.process(doc["tokens"], doc["title"])
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("request notification failed")

    async def process(self, tokens: list[str], title: str, requests: list[dict] | None = None) -> None:
        ctx = self.ctx
        requests = requests if requests is not None else await ctx.requests.match(tokens)
        if not requests:
            return
        links: dict[str, str] = {}
        counts = defaultdict(int)
        mentions: dict[tuple[int, str], list[dict]] = defaultdict(list)
        total = 0
        for req in requests:
            if not await ctx.requests.claim(req["_id"]):
                continue
            total += 1
            if req["key"] not in links:
                link_id = await ctx.links.create(req["tokens"], req["query"])
                links[req["key"]] = start_link(ctx.bot_username, "s", link_id)
            url = links[req["key"]]
            outcome = await self._dm(req, url)
            if outcome == "dm":
                counts["dm"] += 1
                continue
            if outcome == "blocked":
                counts["blocked"] += 1
            if req["chat_id"] < 0 and req["chat_id"] in ctx.approved:
                mentions[(req["chat_id"], url)].append(req)
            elif outcome != "blocked":
                counts["unreachable"] += 1
        for (chat_id, url), reqs in mentions.items():
            counts["mention"] += await self._mention_group(chat_id, url, reqs)
        await self._react_done(requests)
        if total:
            await ctx.requests.count_done(total)
            await self._report(title, total, counts)

    async def _react_done(self, requests: list[dict]) -> None:
        """👍 on the request-channel post of every request that was just fulfilled."""
        seen: set[tuple[int, int]] = set()
        for req in requests:
            ref = (req.get("req_chat"), req.get("req_msg"))
            if not all(ref) or ref in seen:
                continue
            seen.add(ref)
            try:
                await self.ctx.sender.call(ref[0], self.client.send_reaction, ref[0], ref[1], "👍")
            except Exception as exc:  # reactions are a nicety only
                log.info("could not react to request post %s: %r", ref, exc)

    async def _dm(self, req: dict, url: str) -> str:
        ctx, user_id = self.ctx, req["user_id"]
        if not await ctx.users.is_started(user_id):
            return "not_started"
        try:
            await ctx.sender.call(
                user_id, self.client.send_message, user_id,
                script.NOW_AVAILABLE_TXT.format(query=html.escape(req['query'])),
                reply_markup=_markup(url), parse_mode=_HTML)
            return "dm"
        except Exception as exc:
            if type(exc).__name__ in _BLOCKED:
                await ctx.users.mark_blocked(user_id)
                return "blocked"
            log.warning("DM to %s failed: %r", user_id, exc)
            return "failed"

    async def _mention_group(self, chat_id: int, url: str, reqs: list[dict]) -> int:
        sent_to = 0
        unique = {r["user_id"]: r for r in reqs}.values()
        batch = list(unique)
        for i in range(0, len(batch), _MENTIONS_PER_MESSAGE):
            chunk = batch[i:i + _MENTIONS_PER_MESSAGE]
            names = " ".join(_mention(r["user_id"], r["name"]) for r in chunk)
            title = html.escape(chunk[0]["query"])
            try:
                msg = await self.ctx.sender.call(
                    chat_id, self.client.send_message, chat_id,
                    script.NOW_AVAILABLE_GROUP_TXT.format(names=names, query=title),
                    reply_markup=_markup(url), parse_mode=_HTML)
                await self.ctx.scheduler.schedule(chat_id, [msg.id], 600)
                sent_to += len(chunk)
            except Exception as exc:
                log.warning("group mention in %s failed: %r", chat_id, exc)
        return sent_to

    async def _report(self, title: str, total: int, counts: dict) -> None:
        cfg = self.ctx.cfg
        text = script.REQUEST_REPORT_TXT.format(
            title=html.escape(title), total=total, dm=counts["dm"], mention=counts["mention"],
            blocked=counts["blocked"], unreachable=counts["unreachable"])
        chat = cfg.bin_channel or cfg.log_channel
        try:
            await self.ctx.sender.call(chat, self.client.send_message, chat, text, parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not send notification report to %s: %r", chat, exc)


def _markup(url: str):
    return InlineKeyboardMarkup([[btn(script.BTN_GET_FILES, style="success", url=url)]])


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    admin = filters.user(list(cfg.admin_ids))

    async def record_request(user, chat, query_text: str, tokens: list[str],
                             explicit: bool = False) -> dict | None:
        """Save a wanted title. Failed searches are saved silently; an explicit request
        (the Request button or /request) is also posted to the request channel."""
        if not ctx.flags.record_requests:
            return None
        private = chat.type == enums.ChatType.PRIVATE
        req, _ = await ctx.requests.record(
            user.id, user.id if private else chat.id,
            user.first_name or "", query_text, tokens)
        target = cfg.request_channel or cfg.bin_channel
        wanted = explicit or (cfg.auto_post_requests and not set(tokens) <= _CHATTER)
        if wanted and target and not await ctx.requests.channel_post(req["key"]):
            where = "PM" if private else html.escape(chat.title or str(chat.id))
            try:
                sent = await ctx.sender.call(
                    target, app.send_message, target,
                    script.REQUEST_LOG_TXT.format(
                        mention=_mention(user.id, user.first_name), user_id=user.id,
                        query=html.escape(query_text), where=where), parse_mode=_HTML)
                await ctx.requests.set_channel_msg(req["_id"], target, sent.id)
            except Exception as exc:
                log.warning("could not post request to %s: %r", target, exc)
        return req

    async def record(message, query_text: str, tokens: list[str]) -> None:
        await record_request(message.from_user, message.chat, query_text, tokens)

    ctx.record_request = record_request
    ctx.failed_search_hooks.append(record)

    async def requests_view(page: int):
        counts = await ctx.requests.counts()
        pages = page_count(counts["open"], _PER_PAGE)
        page = max(0, min(page, pages - 1))
        rows = await ctx.requests.top_open(_PER_PAGE, page * _PER_PAGE)
        blocks = []
        for i, r in enumerate(rows, page * _PER_PAGE + 1):
            blocks.append(script.OPEN_REQUESTS_LINE.format(
                n={1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}."), query=html.escape(r["query"]),
                requests=r["requests"], users=r["users"], ago=_ago(r.get("last_at"))))
        text = script.OPEN_REQUESTS_TXT.format(
            open=counts["open"], notified=counts["notified"], lines="\n\n".join(blocks) or script.NONE)
        key = ctx.searches.put([r["_id"] for r in rows])
        deletes = [btn(f"🗑 {page * _PER_PAGE + i + 1}", callback_data=f"rl|del|{page}|{key}|{i}")
                   for i in range(len(rows))]
        keyboard = [deletes[i:i + 4] for i in range(0, len(deletes), 4)]
        nav = [btn(f"{page + 1}/{pages} ♻️", callback_data=f"rl|go|{page}")]
        if page > 0:
            nav.insert(0, btn(script.BTN_PREV, callback_data=f"rl|go|{page - 1}"))
        if page + 1 < pages:
            nav.append(btn(script.BTN_NEXT, callback_data=f"rl|go|{page + 1}"))
        keyboard += [nav, [btn(script.BTN_CLOSE, style="danger", callback_data="close|0")]]
        return text, InlineKeyboardMarkup(keyboard)

    @app.on_message(filters.private & filters.command("requests") & admin)
    async def requests_cmd(client, message):
        text, markup = await requests_view(0)
        await message.reply_text(text, parse_mode=_HTML, reply_markup=markup)

    @app.on_message(filters.private & filters.command("clearrequests") & admin)
    async def clear_requests(client, message):
        args = [a.lower() for a in message.command[1:]]
        arg = args[0] if args else ""
        if arg == "all":
            keys, what = await ctx.requests.open_keys(), "all pages"
        elif arg.isdecimal() and int(arg) > 0:
            keys = await ctx.requests.open_keys(_PER_PAGE, (int(arg) - 1) * _PER_PAGE)
            what = f"page {int(arg)}"
        else:
            return await message.reply_text(script.CLEARREQ_USAGE, parse_mode=_HTML)
        if not keys:
            return await message.reply_text(script.CLEARREQ_EMPTY)
        done = args[1:] == ["confirm"]
        if done:
            await ctx.requests.delete_keys(keys)
        text = script.CLEARREQ_DONE if done else script.CLEARREQ_ASK
        await message.reply_text(text.format(count=len(keys), what=what, arg=arg), parse_mode=_HTML)

    @app.on_callback_query(filters.regex(r"^rl\|"))
    async def requests_buttons(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        parts = cq.data.split("|")
        if parts[1] == "del":
            keys = ctx.searches.get(parts[3])
            if not keys:
                return await cq.answer(script.EXPIRED_ADMIN_ALRT, show_alert=True)
            await ctx.requests.delete_key(keys[int(parts[4])])
        text, markup = await requests_view(int(parts[2]))
        try:
            await cq.message.edit_text(text, parse_mode=_HTML, reply_markup=markup)
        except Exception:     # nothing changed since the last refresh
            pass
        await cq.answer()

    # ------------------------------------------------------------------ aliases
    def _split(args: str) -> tuple[str, str] | None:
        if "=" not in args:
            return None
        left, right = (x.strip() for x in args.split("=", 1))
        return (left, right) if left and right else None

    @app.on_message(filters.private & filters.command("alias") & admin)
    async def alias_cmd(client, message):
        args = message.text.split(None, 2)
        action = args[1].lower() if len(args) > 1 else ""
        rest = args[2] if len(args) > 2 else ""
        if action == "add" and (pair := _split(rest)):
            alias, title = pair
            key = " ".join(parse_query(alias))
            if not key or not parse_query(title):
                return await message.reply_text(script.ALIAS_EMPTY)
            await ctx.aliases_repo.set(key, alias, title)
            ctx.aliases[key] = parse_query(title)
            rechecked = await _recheck_requests(key, ctx.aliases[key], title)
            return await message.reply_text(
                script.ALIAS_ADDED.format(alias=html.escape(alias), title=html.escape(title))
                + (script.ALIAS_RECHECKED.format(count=rechecked) if rechecked else ""),
                parse_mode=_HTML)
        if action == "remove" and rest:
            key = " ".join(parse_query(rest))
            ok = await ctx.aliases_repo.remove(key)
            ctx.aliases.pop(key, None)
            return await message.reply_text(script.ALIAS_REMOVED if ok else script.ALIAS_MISSING)
        await message.reply_text(script.ALIAS_USAGE, parse_mode=_HTML)

    async def _recheck_requests(key: str, canonical_tokens: list[str], title: str) -> int:
        """Open requests that used the new alias may be satisfiable right now."""
        waiting = await ctx.requests.open_by_key(key)
        found = 0
        for req in waiting:
            files, _ = await ctx.files.search(canonical_tokens, 0, 1)
            if files and ctx.notifier is not None:
                await ctx.requests.set_tokens(req["_id"], canonical_tokens)
                await ctx.notifier.process(canonical_tokens, title, [{**req, "tokens": canonical_tokens,
                                                                       "key": " ".join(sorted(canonical_tokens))}])
                found += 1
        return found

    @app.on_message(filters.private & filters.command("aliases") & admin)
    async def aliases_cmd(client, message):
        rows = await ctx.aliases_repo.all()
        lines = [f"• <code>{html.escape(r['alias'])}</code> → {html.escape(r['title'])}" for r in rows[:60]]
        await message.reply_text(script.ALIASES_TXT.format(lines="\n".join(lines) or script.NONE_YET),
                                 parse_mode=_HTML)
