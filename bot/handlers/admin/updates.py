"""Update-channel posting (one post per title) and /route management."""
from __future__ import annotations

import asyncio
import logging

from pyrogram import enums, filters
from pyrogram.errors import MessageNotModified
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.media.posttext import Batch, build_post, merge_summary, summarize
from bot.services.search.query import parse_query
from bot.services.chat.ui import btn
from bot.services.chat.format import start_link
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML


class UpdatePoster:
    def __init__(self, ctx: AppContext, client) -> None:
        self.ctx, self.client = ctx, client

    async def run(self) -> None:
        while True:
            await asyncio.sleep(1)
            for batch in self.ctx.batcher.pop_ready():
                try:
                    await self.post(batch)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    log.exception("update post failed for %s", batch.key)

    async def post(self, batch: Batch) -> None:
        """Announce a new title at once; later files of it are added to the same post."""
        ctx = self.ctx
        targets = ctx.routes_for(batch.source)
        if not targets:
            return
        fresh = summarize(batch.docs)
        title_norm = batch.docs[0]["title_norm"]
        photo, meta = await ctx.posters.for_title(fresh["title"], title_norm, fresh["year"],
                                                  fresh["is_series"])
        # same film or series = same post, however its files were named
        canon = f"tmdb{meta['id']}" if meta and meta.get("id") else batch.key[1]
        for target in targets:
            key = f"{target}|{canon}"
            old = await ctx.posted.get(key)
            summary = merge_summary(old["summary"], fresh) if old else dict(fresh)
            text, markup = await self._compose(summary, meta, title_norm)
            if old:
                if summary == old["summary"] or await self._edit(target, old, text, markup):
                    await ctx.posted.save(key, old["message_id"], old["photo"], summary,
                                          ctx.cfg.update_cooldown_hours)
                    continue
            sent = await self._send(target, photo, text, markup)
            if sent is not None:
                await ctx.posted.save(key, sent.id, bool(sent.photo), summary,
                                      ctx.cfg.update_cooldown_hours)

    async def _compose(self, summary: dict, meta: dict | None, title_norm: str):
        ctx = self.ctx
        shown = dict(summary)
        if shown["is_series"]:
            shown["overview"] = await ctx.files.seasons_overview(title_norm)
        tokens = parse_query(summary["title"])
        if summary["is_series"] and len(summary["seasons"]) == 1:
            tokens.append(f"s{summary['seasons'][0]:02d}")
        link_id = await ctx.links.create(tokens, summary["title"])
        markup = InlineKeyboardMarkup([[btn(
            script.BTN_GET_FILES, style="success", url=start_link(ctx.bot_username, "s", link_id))]])
        return build_post(shown, meta), markup

    async def _edit(self, target: int, old: dict, text: str, markup) -> bool:
        """False when the old post is gone and a new one is needed."""
        fn = self.client.edit_message_caption if old["photo"] else self.client.edit_message_text
        try:
            await self.ctx.sender.edit(target, fn, target, old["message_id"], text,
                                       reply_markup=markup, parse_mode=_HTML)
        except MessageNotModified:
            pass
        except Exception as exc:
            log.info("could not edit update post in %s: %r", target, exc)
            return False
        return True

    async def _send(self, target: int, photo: str | None, text: str, markup):
        sender = self.ctx.sender
        try:
            if photo:
                try:
                    return await sender.call(target, self.client.send_photo, target,
                                             await self.ctx.posters.prepare(photo),
                                             caption=text, reply_markup=markup, parse_mode=_HTML)
                except Exception as exc:  # bad image link: post the text alone
                    log.info("photo post failed (%r); sending text only", exc)
            return await sender.call(target, self.client.send_message, target, text,
                                     reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not post to update channel %s: %r", target, exc)
            return None


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))

    async def reload_routes() -> None:
        ctx.db_routes = await ctx.routes_repo.all()

    @app.on_message(filters.private & filters.command("route") & admin)
    async def route_cmd(client, message):
        args = message.command[1:]
        usage = script.ROUTE_USAGE
        if len(args) < 2 or args[0].lower() not in ("add", "remove"):
            return await message.reply_text(usage, parse_mode=_HTML)
        try:
            ids = [int(x) for x in args[1:3]]
        except ValueError:
            return await message.reply_text(usage, parse_mode=_HTML)
        if args[0].lower() == "add":
            if len(ids) < 2:
                return await message.reply_text(usage, parse_mode=_HTML)
            try:
                me = await client.get_chat_member(ids[1], "me")
                if me.status not in (enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER):
                    raise PermissionError
            except Exception:
                return await message.reply_text(script.ROUTE_NEED_ADMIN)
            await ctx.routes_repo.add(ids[0], ids[1])
            await reload_routes()
            return await message.reply_text(script.ROUTE_ADDED)
        removed = await ctx.routes_repo.remove(ids[0], ids[1] if len(ids) > 1 else None)
        await reload_routes()
        env_note = script.ROUTE_ENV_NOTE if any(
            s == ids[0] for s, _ in ctx.cfg.update_routes) else ""
        await message.reply_text((script.ROUTE_REMOVED if removed else script.ROUTE_MISSING) + env_note)

    @app.on_message(filters.private & filters.command("routes") & admin)
    async def routes_cmd(client, message):
        merged: dict[int, list[int]] = {}
        for src, targets in ctx.cfg.update_routes:
            merged.setdefault(src, []).extend(targets)
        for src, targets in ctx.db_routes.items():
            merged.setdefault(src, []).extend(targets)
        lines = [f"<code>{src}</code> → " + ", ".join(f"<code>{t}</code>" for t in dict.fromkeys(ts))
                 for src, ts in merged.items()]
        await message.reply_text(script.ROUTES_TXT.format(lines="\n".join(lines) or script.NONE),
                                 parse_mode=_HTML)
