"""Channel auto-indexing, manual /index, and /connect management."""
from __future__ import annotations

import asyncio
import html
import logging
import re
import time
import zlib
from collections import deque
from datetime import datetime, timezone

from pyrogram import enums, filters
from pyrogram.errors import FloodWait
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.ui import btn
from bot.services.search.indexer import MediaInfo, build_doc, parse_index_args
from bot.Script import script

_HTML = enums.ParseMode.HTML
log = logging.getLogger(__name__)
_BATCH = 200  # get_messages accepts up to 200 ids per call
_AHEAD = 2    # pages read in advance while earlier ones are saved
_GAP = 2.0    # shortest time between page requests (200 posts each)
_DB_OPS = 80  # writes per second per database; free MongoDB allows 100, the rest is for searches
_FLUSH = 10   # batches between writing the title list and the word statistics


def _cover(media) -> str | None:
    """The custom thumbnail ("cover") set on a video, if any."""
    cover = getattr(media, "video_cover", None) or getattr(media, "cover", None)
    if isinstance(cover, (list, tuple)):
        cover = cover[-1] if cover else None
    return getattr(cover, "file_id", None)


def extract_media(message) -> MediaInfo | None:
    media = message.video or message.document or message.audio
    if media is None:
        return None
    kind = "video" if message.video else "audio" if message.audio else "document"
    return MediaInfo(
        unique_id=media.file_unique_id, file_id=media.file_id,
        file_name=getattr(media, "file_name", None), file_size=media.file_size or 0,
        mime_type=getattr(media, "mime_type", None), kind=kind,
        caption=message.caption, chat_id=message.chat.id, message_id=message.id,
        cover=_cover(media))


def _bar(frac: float, width: int = 12) -> str:
    filled = max(0, min(width, int(frac * width)))
    return "▰" * filled + "▱" * (width - filled)


def _clock(seconds: float) -> str:
    seconds = int(max(0, seconds))
    h, rest = divmod(seconds, 3600)
    m, sec = divmod(rest, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


_LINK = re.compile(r"^(?:https?://)?(?:t\.me|telegram\.me|telegram\.dog)/(c/)?([\w\-]+)/(\d+)/?$", re.I)


def _origin(message) -> tuple[int | str, int] | None:
    """(channel, message id) of a forwarded channel post or a pasted post link."""
    origin = getattr(message, "forward_origin", None)
    chat, mid = getattr(origin, "chat", None), getattr(origin, "message_id", None)
    if chat is None or not mid:
        chat = getattr(message, "forward_from_chat", None)
        mid = getattr(message, "forward_from_message_id", None)
    if chat is not None and mid:
        return chat.id, mid
    link = _LINK.match((message.text or "").strip())
    if link:
        private, ref, last = link.groups()
        if private and ref.isdigit():
            return int(f"-100{ref}"), int(last)
        if not private:
            return f"@{ref}", int(last)
    return None


async def _is_index_source(_, __, message) -> bool:
    return _origin(message) is not None


_index_source = filters.create(_is_index_source)


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))
    skip = {"n": 0}      # /setskip: posts up to this id are not indexed (until restart)

    def make_doc(message) -> tuple[str, dict | None]:
        """Parse one message in memory: (status, document)."""
        info = extract_media(message)
        if info is None:
            return "skipped", None               # not a video, document or audio file
        doc = build_doc(info, datetime.now(timezone.utc), ctx.cfg.index_caption, ctx.cleaner,
                        keep_caption="{file_caption}" in ctx.cfg.file_caption)
        if doc is None:
            return "unnamed", None               # no usable file name or caption
        return "ok", doc

    async def learn(docs: list[dict]) -> int:
        """Count tag words; returns how many words were written."""
        files = [(words, zlib.crc32(d["title_norm"].encode())) for d in docs
                 if (words := ctx.cleaner.candidates(d["file_name"]))]
        promoted = await ctx.badwords.record(files, ctx.cfg.learn_min_files, ctx.cfg.learn_min_titles)
        for candidate in promoted:
            await ctx.announce_bad_word(candidate)
        return len({w for words, _ in files for w in words})

    async def notify(saved: list[dict]) -> None:
        """Queue only the files that answer an open request (one query per batch)."""
        if not saved or ctx.notifier is None or not ctx.flags.notify_requests:
            return
        wanted = await ctx.requests.open_tokens()
        for doc in saved:
            tokens = set(doc["tokens"])
            if any(words <= tokens for words in wanted):
                ctx.notifier.enqueue(doc)

    async def store(docs: list[dict], later: dict | None = None) -> dict:
        """Write a batch and run the follow-ups. With `later`, small writes are collected."""
        res = await ctx.files.save_batch(docs, dedupe=ctx.flags.dedupe_old_files,
                                         titles_later=None if later is None else later["titles"])
        saved = res["saved"]
        if saved and ctx.flags.learn_bad_words and ctx.announce_bad_word is not None:
            if later is not None:
                later["learn"] += saved
            else:
                try:
                    await learn(saved)
                except Exception:
                    log.exception("bad-word learning failed")
        try:
            await notify(saved)
        except Exception:
            log.exception("request matching failed")
        return res

    async def flush(later: dict) -> int:
        """Write what was collected; returns the number of write operations."""
        titles, docs = later["titles"], later["learn"]
        later["titles"], later["learn"] = {}, []
        ops = len(titles)
        try:
            await ctx.files.flush_titles(titles)
            if docs:
                ops += await learn(docs)
        except Exception:
            log.exception("could not write titles or word statistics")
        return ops

    @app.on_message(filters.channel & (filters.video | filters.document | filters.audio))
    async def on_channel_media(client, message):
        if message.chat.id not in ctx.channel_ids:
            return
        try:
            _, doc = make_doc(message)
            if doc is None:
                return
            res = await store([doc])
            if res["saved"] and ctx.routes_for(message.chat.id):
                ctx.batcher.add(message.chat.id, doc)   # fresh uploads only, not /index
        except Exception:
            log.exception("auto-index failed for %s/%s", message.chat.id, message.id)

    @app.on_edited_message(filters.channel & (filters.video | filters.document | filters.audio))
    async def on_channel_edit(client, message):
        """A new thumbnail or caption on an indexed post is picked up straight away."""
        if message.chat.id in ctx.channel_ids:
            _, doc = make_doc(message)
            if doc is not None:
                await ctx.files.save_batch([doc], dedupe=ctx.flags.dedupe_old_files)

    async def run_index(client, status, chat, first: int, last: int, title: str = "") -> None:
        counts = {"saved": 0, "duplicate": 0, 
                  "deleted": 0, "skipped": 0, "failed": 0}
        started = time.monotonic()
        total = last - first + 1
        panel = {"at": 0.0}
        cancel_markup = InlineKeyboardMarkup([[btn(script.BTN_STOP, style="danger", callback_data="ix|stop")]])

        gate = asyncio.Lock()
        pace = {"next": 0.0}
        editing: dict = {"task": None}

        async def fetch(ids: list[int]):
            # not through ctx.sender: its one-message-per-second chat limit is meant for sends
            for attempt in range(5):
                try:
                    async with gate:             # one request at a time, a short gap apart
                        await asyncio.sleep(max(0, pace["next"] - time.monotonic()))
                        pace["next"] = time.monotonic() + _GAP
                        return await client.get_messages(chat, ids)
                except FloodWait as exc:
                    log.warning("indexing: FloodWait %ss", exc.value)
                    await asyncio.sleep(exc.value + 1)
                except Exception as exc:
                    log.warning("get_messages failed: %r", exc)
                    break
            counts["failed"] += len(ids)
            return []

        async def show(at: int, done: bool = False, cancelled: bool = False, force: bool = False):
            now = time.monotonic()
            if not (done or force) and now - panel["at"] < 5:
                return
            panel["at"] = now
            elapsed = now - started
            seen = max(0, at - first + 1)
            speed = seen / elapsed if elapsed > 0 else 0
            eta = (total - seen) / speed if speed > 0 else 0
            state = (script.STATUS_STOPPED if cancelled else
                     script.STATUS_DONE if done else script.STATUS_RUNNING)
            text = script.INDEX_TITLE_TXT.format(title=html.escape(title)) if title else ""
            text += script.INDEX_PANEL_TXT.format(
                seen=f"{seen:,}", total=f"{total:,}", saved=f"{counts['saved']:,}",
                duplicate=f"{counts['duplicate']:,}",
                deleted=f"{counts['deleted']:,}",
                skipped=f"{counts['skipped']:,}", failed=f"{counts['failed']:,}", speed=f"{speed:.1f}", elapsed=_clock(elapsed),
                eta="-" if done else _clock(eta), status=state, percent=seen * 100 // total,
                bar=_bar(seen / total))
            async def edit() -> None:
                try:
                    await ctx.sender.edit(status.chat.id, status.edit_text, text,
                                          parse_mode=_HTML,
                                          reply_markup=None if done else cancel_markup)
                except Exception:
                    pass

            # a slow status edit must never hold up indexing
            running = editing["task"]
            if done:
                if running is not None:
                    await running
                await edit()
            elif running is None or running.done():
                editing["task"] = asyncio.create_task(edit())

        async with ctx.index_lock:
            ctx.index_cancel.clear()
            starts = iter(range(first, last + 1, _BATCH))
            pending: deque = deque()       # (ids, task), oldest first so posts stay in order

            def read_ahead() -> None:
                while len(pending) < _AHEAD and (c := next(starts, None)) is not None:
                    ids = list(range(c, min(c + _BATCH, last + 1)))
                    pending.append((ids, asyncio.create_task(fetch(ids))))

            at = first - 1
            later: dict = {"titles": {}, "learn": []}
            batch_no = 0
            read_ahead()
            while pending:
                if ctx.index_cancel.is_set():
                    for _, task in pending:
                        task.cancel()
                    break
                ids, task = pending.popleft()
                messages = await task
                read_ahead()
                docs: list[dict] = []
                for m in messages:
                    if m is None or getattr(m, "empty", False):
                        counts["deleted"] += 1
                        continue
                    try:
                        kind, doc = make_doc(m)
                    except Exception:
                        counts["failed"] += 1
                        continue
                    if kind == "ok":
                        docs.append(doc)
                    else:
                        counts["skipped"] += 1      # not media, or nothing to name it by
                began, ops = time.monotonic(), 0
                try:
                    res = await store(docs, later)
                    ops = res.get("per_db", 0)
                    counts["saved"] += len(res["saved"])
                    counts["duplicate"] += res["duplicate"]
                except Exception:
                    log.exception("batch write failed")
                    counts["failed"] += len(docs)
                batch_no += 1
                if batch_no % _FLUSH == 0:
                    ops += await flush(later)
                if (spent := time.monotonic() - began) > 8:
                    log.warning("indexing: database took %.0fs for one batch", spent)
                if (wait := ops / _DB_OPS - (time.monotonic() - began)) > 0:
                    await asyncio.sleep(wait)
                at = ids[-1]
                await show(at)
            await flush(later)
            cancelled = ctx.index_cancel.is_set()
        await show(min(at, last), done=True, cancelled=cancelled)
        if ctx.cfg.log_channel:
            try:
                await ctx.sender.call(ctx.cfg.log_channel, client.send_message, ctx.cfg.log_channel,
                                      script.INDEX_FINISHED_LOG.format(
                                          title=html.escape(title or str(chat)), saved=f"{counts['saved']:,}",
                                          duplicate=f"{counts['duplicate']:,}"),
                                      parse_mode=_HTML)
            except Exception:
                pass

    async def begin(client, reply_to: int, chat, first: int, last: int) -> None:
        async def say(text: str):
            return await client.send_message(reply_to, text, parse_mode=_HTML)

        if ctx.index_lock.locked():
            return await say(script.INDEX_BUSY_TXT)
        first = max(first, skip["n"] + 1)
        if first > last:
            return await say(script.SKIP_ALL_TXT.format(skip=skip["n"]))
        title = ""
        try:
            info = await client.get_chat(chat)
            title = info.title or ""
            if info.id not in ctx.channel_ids:     # forwarded from a new channel: connect it too
                await ctx.channels.add(info.id, title or str(info.id))
                ctx.channel_ids.add(info.id)
        except Exception as exc:
            return await say(script.INDEX_NO_ACCESS_TXT.format(error=html.escape(str(exc))))
        status = await say(script.INDEX_STARTING_TXT)
        asyncio.create_task(run_index(client, status, chat, first, last, title))

    @app.on_message(filters.private & filters.command("index") & admin)
    async def index_cmd(client, message):
        parsed = parse_index_args(message.command[1:])
        if parsed is None:
            return await message.reply_text(script.INDEX_USAGE_TXT, parse_mode=_HTML)
        chat, first, last = parsed
        await begin(client, message.chat.id, chat, first, last)

    @app.on_message(filters.private & filters.incoming & admin & _index_source, group=-3)
    async def on_forwarded(client, message):
        ref, last = _origin(message)
        try:
            chat = await client.get_chat(ref)
        except Exception as exc:
            await message.reply_text(script.INDEX_NO_ACCESS_TXT.format(error=html.escape(str(exc))),
                                     parse_mode=_HTML)
        else:
            if ctx.index_lock.locked():
                await message.reply_text(script.INDEX_BUSY_TXT, parse_mode=_HTML)
            else:
                rows = [[btn(script.BTN_INDEX_ALL, style="success", callback_data=f"ix|all|{chat.id}|{last}")],
                        [btn(script.BTN_CANCEL, style="danger", callback_data="ix|no")]]
                await message.reply_text(
                    script.INDEX_CONFIRM_TXT.format(title=html.escape(chat.title or str(chat.id)),
                                                    last=f"{last:,}", skip=skip["n"]),
                    parse_mode=_HTML, reply_markup=InlineKeyboardMarkup(rows))
        message.stop_propagation()     # raises, so it has to be the last line

    @app.on_callback_query(filters.regex(r"^ix\|"))
    async def index_buttons(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        parts = cq.data.split("|")
        action = parts[1]
        if action == "stop":
            ctx.index_cancel.set()
            return await cq.answer(script.STOPPING_ALRT)
        if action == "no":
            await cq.answer()
            return await cq.message.delete()
        chat_id, last = int(parts[2]), int(parts[3])
        first = 1
        await cq.answer(script.STARTED_ALRT)
        await cq.message.delete()
        await begin(client, cq.message.chat.id, chat_id, first, last)

    @app.on_message(filters.private & filters.command("setskip") & admin)
    async def setskip(client, message):
        value = message.command[1] if len(message.command) > 1 else ""
        if not value.isdecimal():
            return await message.reply_text(script.SKIP_USAGE_TXT, parse_mode=_HTML)
        skip["n"] = int(value)
        await message.reply_text(script.SKIP_SET_TXT.format(skip=skip["n"]), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("index_cancel") & admin)
    async def index_cancel(client, message):
        ctx.index_cancel.set()
        await message.reply_text(script.INDEX_CANCELLING_TXT, parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("connect") & admin)
    async def connect(client, message):
        try:
            chat_id = int(message.command[1])
            chat = await client.get_chat(chat_id)
        except (IndexError, ValueError):
            return await message.reply_text(script.CONNECT_USAGE)
        except Exception as exc:
            return await message.reply_text(script.CONNECT_FAILED.format(error=html.escape(str(exc))))
        await ctx.channels.add(chat_id, chat.title or str(chat_id))
        ctx.channel_ids.add(chat_id)
        await message.reply_text(script.CONNECTED_TXT.format(title=html.escape(chat.title or "")))

    @app.on_message(filters.private & filters.command("disconnect") & admin)
    async def disconnect(client, message):
        try:
            chat_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.DISCONNECT_USAGE)
        removed = await ctx.channels.remove(chat_id)
        ctx.channel_ids.discard(chat_id)
        note = "" if chat_id not in ctx.cfg.channels else script.ENV_CHANNEL_NOTE
        await message.reply_text((script.DISCONNECTED_TXT if removed else script.NOT_CONNECTED_TXT) + note)

    @app.on_message(filters.private & filters.command("channels") & admin)
    async def channels(client, message):
        rows = await ctx.channels.all()
        lines = [f"• <code>{r['_id']}</code> {html.escape(r.get('title', ''))}" for r in rows]
        lines += [f"• <code>{c}</code> (env)" for c in ctx.cfg.channels if c not in {r['_id'] for r in rows}]
        await message.reply_text(script.CHANNELS_TXT.format(lines="\n".join(lines) or script.NONE_YET))
