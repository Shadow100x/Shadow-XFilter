"""Access gate in front of file delivery: force subscribe, then verification."""
from __future__ import annotations

import html
import logging
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from pyrogram import enums, filters
from pyrogram.errors import UserNotParticipant
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.format import fmt_duration, mention, start_link
from bot.services.chat.ui import btn
from bot.handlers.user.delivery import deliver
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_JOINED_TTL = 60.0


class AccessGate:
    def __init__(self, ctx: AppContext, client) -> None:
        self.ctx, self.client = ctx, client
        self.ids: set[int] = set(ctx.cfg.fsub_channels)
        self.docs: dict[int, dict] = {}
        self._ok: dict[tuple[int, int], float] = {}
        self._alerted: dict[str, float] = {}

    async def load(self) -> None:
        for doc in await self.ctx.fsub_repo.all():
            self.docs[doc["_id"]] = doc
            self.ids.add(doc["_id"])

    async def alert(self, key: str, text: str, gap: float = 600.0) -> None:
        now = time.monotonic()
        if now - self._alerted.get(key, -1e9) < gap:
            return
        self._alerted[key] = now
        cfg = self.ctx.cfg
        try:
            await self.ctx.sender.call(cfg.log_channel, self.client.send_message, cfg.log_channel,
                                       script.ALERT_TXT.format(text=text))
        except Exception:
            log.warning("could not send alert: %s", text)

    # ------------------------------------------------------------ force subscribe
    async def _channel(self, chat_id: int) -> dict | None:
        """Title and invite link for a force-subscribe channel (created on first use)."""
        if chat_id in self.docs:
            return self.docs[chat_id]
        try:
            chat = await self.client.get_chat(chat_id)
            link = (await self.client.create_chat_invite_link(
                chat_id, name="fsub", creates_join_request=True)).invite_link
        except Exception as exc:
            await self.alert(f"fsub-{chat_id}", script.ALERT_FSUB_UNUSABLE.format(
                chat_id=chat_id, error=type(exc).__name__))
            return None
        await self.ctx.fsub_repo.save(chat_id, chat.title or str(chat_id), link, True)
        self.docs[chat_id] = {"_id": chat_id, "title": chat.title or str(chat_id), "link": link}
        return self.docs[chat_id]

    async def _joined(self, user_id: int, chat_id: int) -> bool:
        now = time.monotonic()
        if now - self._ok.get((user_id, chat_id), -1e9) < _JOINED_TTL:
            return True
        joined = False
        if await self.ctx.fsub_repo.has_request(chat_id, user_id):
            joined = True                                   # asked to join: good enough
        else:
            try:
                member = await self.client.get_chat_member(chat_id, user_id)
                joined = member.status not in (enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT)
            except UserNotParticipant:
                joined = False
            except Exception as exc:  # misconfiguration must not lock everyone out
                await self.alert(f"fsub-{chat_id}", script.ALERT_FSUB_CHECK.format(
                    chat_id=chat_id, error=type(exc).__name__))
                joined = True
        if joined:
            if len(self._ok) > 20000:
                self._ok.clear()
            self._ok[(user_id, chat_id)] = now
        return joined

    async def _mention(self, user_id: int) -> str:
        return mention(user_id, await self.ctx.users.name(user_id))

    async def _fsub_prompt(self, user_id: int, missing: list[dict], unique_id: str) -> None:
        rows = [[btn(script.BTN_JOIN.format(title=d["title"])[:40], url=d["link"])] for d in missing]
        rows.append([btn(script.BTN_TRY_AGAIN, style="success", callback_data=f"ft|{unique_id}")])
        sent = await self.ctx.sender.call(
            user_id, self.client.send_message, user_id,
            script.FORCESUB_TXT.format(name=await self._mention(user_id)),
            reply_markup=InlineKeyboardMarkup(rows), parse_mode=_HTML)
        await self.ctx.scheduler.schedule(user_id, [sent.id], 600)

    # --------------------------------------------------------------- verification
    async def _verify_ok(self, user_id: int, unique_id: str) -> bool:
        ctx, cfg = self.ctx, self.ctx.cfg
        if not ctx.shortener.enabled:
            await self.alert("shortener-config", script.ALERT_SHORTENER_CONFIG)
            return True
        if await ctx.verify.has_access(user_id):
            return True
        stage = await ctx.verify.next_stage(user_id)
        token = await ctx.verify.issue(user_id, stage, unique_id, cfg.verify_link_minutes)
        short = await ctx.shortener.shorten(start_link(ctx.bot_username, "v", token))
        if short is None:
            await self.alert("shortener-down", script.ALERT_SHORTENER_DOWN)
            return True
        hours = cfg.verify_gap_hours[min(stage, len(cfg.verify_gap_hours)) - 1]
        prompts = (script.VERIFICATION_TEXT, script.SECOND_VERIFICATION_TEXT, script.THIRD_VERIFICATION_TEXT)
        rows = [[btn(script.BTN_VERIFY, style="success", url=short)]]
        if cfg.tutorial_url:
            rows.append([btn(script.BTN_HOW_VERIFY, url=cfg.tutorial_url)])
        if ctx.flags.premium:
            rows.append([btn(script.BTN_SKIP_PREMIUM, callback_data="pm|plans")])
        sent = await ctx.sender.call(
            user_id, self.client.send_message, user_id,
            prompts[min(stage, 3) - 1].format(name=await self._mention(user_id), stage=stage,
                                            stages=cfg.verify_stages, duration=fmt_duration(int(hours * 3600))),
            reply_markup=InlineKeyboardMarkup(rows), parse_mode=_HTML)
        await ctx.scheduler.schedule(user_id, [sent.id], 900)
        return False

    async def complete(self, client, user_id: int, token: str) -> None:
        ctx, cfg = self.ctx, self.ctx.cfg
        result, doc = await ctx.verify.complete(token, user_id, cfg.verify_min_seconds,
                                                cfg.verify_gap_hours, cfg.verify_stages)
        messages = {"invalid": script.VERIFY_INVALID, "used": script.VERIFY_USED,
                    "wrong_user": script.VERIFY_WRONG_USER, "too_fast": script.VERIFY_TOO_FAST}
        if result != "ok":
            return await ctx.sender.call(user_id, client.send_message, user_id, messages[result],
                                         parse_mode=_HTML)
        done = (script.VERIFY_COMPLETE_TEXT, script.SECOND_VERIFY_COMPLETE_TEXT,
                script.THIRD_VERIFY_COMPLETE_TEXT)[min(doc.get("stage", 1), 3) - 1]
        await ctx.sender.call(user_id, client.send_message, user_id,
                              done.format(name=await self._mention(user_id),
                                          duration=fmt_duration(int(doc['hours'] * 3600))),
                              parse_mode=_HTML)
        await self._log_verified(client, user_id, min(doc.get("stage", 1), 3))
        if doc.get("pending_file"):
            await deliver(ctx, client, user_id, doc["pending_file"])

    async def _log_verified(self, client, user_id: int, number: int) -> None:
        channel = self.ctx.cfg.verify_log_channel
        if not channel:
            return
        today = datetime.now(ZoneInfo(self.ctx.cfg.timezone)).strftime("%d %B %Y")
        try:
            await self.ctx.sender.call(channel, client.send_message, channel, script.VERIFIED_LOG_TEXT.format(
                name=await self._mention(user_id), user_id=user_id, date=today, number=number),
                parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not write to VERIFY_LOG_CHANNEL: %r", exc)
            await self.alert("verify-log", script.ALERT_VERIFY_LOG)

    # ------------------------------------------------------------------- the gate
    async def check(self, client, user_id: int, unique_id: str) -> bool:
        ctx, flags = self.ctx, self.ctx.flags
        if ctx.is_admin(user_id):
            return True
        if flags.premium and await ctx.premium.is_active(user_id):
            return True                                     # premium skips both checks
        if flags.fsub and self.ids:
            missing = []
            for chat_id in self.ids:
                if not await self._joined(user_id, chat_id):
                    doc = await self._channel(chat_id)
                    if doc:
                        missing.append(doc)
            if missing:
                await self._fsub_prompt(user_id, missing, unique_id)
                return False
        if flags.verification and not await self._verify_ok(user_id, unique_id):
            return False
        return True


def register(app, ctx: AppContext) -> AccessGate:
    gate = AccessGate(ctx, app)
    ctx.gate, ctx.alert, ctx.verify_start = gate.check, gate.alert, gate.complete
    ctx.fsub_load = gate.load
    admin = filters.user(list(ctx.cfg.admin_ids))

    @app.on_callback_query(filters.regex(r"^ft\|"))
    async def try_again(client, cq):
        await cq.answer()
        try:
            await cq.message.delete()
        except Exception:
            pass
        await deliver(ctx, client, cq.from_user.id, cq.data.split("|", 1)[1])

    @app.on_chat_join_request()
    async def join_request(client, req):
        if req.chat.id not in gate.ids:
            return
        await ctx.fsub_repo.add_request(req.chat.id, req.from_user.id)
        gate._ok[(req.from_user.id, req.chat.id)] = time.monotonic()
        if ctx.flags.fsub_auto_approve:
            try:
                await req.approve()
            except Exception:
                log.debug("could not approve join request", exc_info=True)

    @app.on_message(filters.private & filters.command("fsub") & admin)
    async def fsub_cmd(client, message):
        args = message.command[1:]
        if args:
            args[0] = args[0].lower()
        if not args:
            lines = [f"• <code>{c}</code> {html.escape((gate.docs.get(c) or {}).get('title', ''))}"
                     for c in sorted(gate.ids)]
            return await message.reply_text(script.FSUB_LIST_TXT.format(lines="\n".join(lines) or script.NONE),
                                            parse_mode=_HTML)
        try:
            chat_id = int(args[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.FSUB_USAGE, parse_mode=_HTML)
        if args[0] == "remove":
            ok = await ctx.fsub_repo.remove(chat_id)
            gate.ids.discard(chat_id)
            gate.docs.pop(chat_id, None)
            return await message.reply_text(script.FSUB_REMOVED if ok else script.FSUB_NOT_ADDED)
        if args[0] != "add":
            return await message.reply_text(script.FSUB_USAGE, parse_mode=_HTML)
        public = len(args) > 2 and args[2].lower() == "public"
        try:
            chat = await client.get_chat(chat_id)
            if public:
                link = f"https://t.me/{chat.username}" if chat.username else await client.export_chat_invite_link(chat_id)
            else:
                link = (await client.create_chat_invite_link(chat_id, name="fsub", creates_join_request=True)).invite_link
        except Exception as exc:
            return await message.reply_text(script.FSUB_NEED_ADMIN.format(error=type(exc).__name__))
        await ctx.fsub_repo.save(chat_id, chat.title or str(chat_id), link, not public)
        gate.ids.add(chat_id)
        gate.docs[chat_id] = {"_id": chat_id, "title": chat.title or str(chat_id), "link": link}
        await message.reply_text(script.FSUB_ADDED.format(
            title=html.escape(chat.title or ""), kind=script.FSUB_PUBLIC if public else script.FSUB_REQUEST),
            parse_mode=_HTML)

    return gate
