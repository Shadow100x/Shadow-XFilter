"""Premium: plans, UPI proof review, Telegram Stars, referrals, redeem codes, reminders."""
from __future__ import annotations

import asyncio
import html
import logging
import time
from datetime import datetime, timezone

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup, LabeledPrice

from bot.context import AppContext
from bot.services.chat.format import fmt_duration, mention as _mention, start_link
from bot.services.chat.ui import btn
from bot.Script import script

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_PROOF_WINDOW = 1800            # seconds a user has to send the screenshot
_REDEEM_TRIES, _REDEEM_WINDOW = 5, 600


def _until(exp) -> str:
    return exp.strftime("%d %b %Y, %H:%M UTC")


def register(app, ctx: AppContext) -> None:
    cfg = ctx.cfg
    admin = filters.user(list(cfg.admin_ids))
    awaiting: dict[int, tuple[str, float]] = {}      # user -> (payment id, deadline)
    redeem_fails: dict[int, list[float]] = {}
    plans = {days: (inr, stars) for days, inr, stars in cfg.premium_plans}

    async def plog(text: str, **kwargs):
        chat = cfg.premium_log_channel or cfg.log_channel
        try:
            return await ctx.sender.call(chat, app.send_message, chat, text, parse_mode=_HTML, **kwargs)
        except Exception as exc:
            log.warning("could not write to the premium log: %r", exc)

    async def activate(user_id: int, days: int, source: str, name: str = "") -> object:
        exp = await ctx.premium.grant(user_id, days, source)
        await plog(script.PREMIUM_LOG_TXT.format(
            mention=_mention(user_id, name or await ctx.users.name(user_id)), user_id=user_id,
            days=days, source=source, until=_until(exp)))
        return exp

    async def dm(user_id: int, text: str, **kw) -> None:
        try:
            await ctx.sender.call(user_id, app.send_message, user_id, text, parse_mode=_HTML, **kw)
        except Exception as exc:
            log.info("could not DM %s: %s", user_id, type(exc).__name__)

    async def qr_photo() -> str:
        saved = await ctx.pool.primary.settings.find_one({"_id": "upi_qr"})
        return (saved or {}).get("photo_id") or cfg.upi_qr

    async def upi_ready() -> bool:
        return cfg.premium_upi and bool(cfg.upi_id or await qr_photo())

    def screenshot_row() -> list[list]:
        return [[btn(script.BTN_SCREENSHOT, url=cfg.owner_url)]] if cfg.owner_url else []

    async def log_check(user_id: int, name: str) -> None:
        await plog(script.PLAN_CHECK_LOG.format(
            bot=ctx.bot_username, user_id=user_id, mention=_mention(user_id, name)))

    # ------------------------------------------------------------------ pages
    def main_view(name: str) -> tuple[str, InlineKeyboardMarkup]:
        rows = [[btn(script.BTN_BUY, style="success", callback_data="pm|buy")],
                [btn(script.BTN_REFER, callback_data="pm|refer"),
                 btn(script.BTN_TRIAL, callback_data="pm|trial")],
                [btn(script.BTN_HOME, callback_data="st|home")]]
        return script.PLANS_HEADER.format(name=name), InlineKeyboardMarkup(rows)

    def buy_view() -> tuple[str, InlineKeyboardMarkup]:
        lines = []
        for days, (inr, stars) in plans.items():
            price = " / ".join(x for x in (
                f"{inr} ₹" if inr and cfg.premium_upi else "",
                f"{stars} ⭐" if stars and ctx.flags.premium_stars else "") if x)
            if price:
                lines.append(script.PLAN_LINE.format(days=f"{days:02d}", price=price))
        methods = []
        if ctx.flags.premium_stars:
            methods.append(btn(script.BTN_STAR, callback_data="pm|stars"))
        if cfg.premium_upi:
            methods.append(btn(script.BTN_UPI, callback_data="pm|upi"))
        rows = [methods] if methods else []
        rows.append([btn(script.BTN_BACK, callback_data="pm|back")])
        return script.BUY_TXT.format(plans="\n".join(lines)), InlineKeyboardMarkup(rows)

    def plan_rows(method: str) -> list[list]:
        buttons = []
        for days, (inr, stars) in plans.items():
            amount = stars if method == "stars" else inr
            if amount:
                label = f"{days}ᴅ · {amount}⭐" if method == "stars" else f"{days}ᴅ · ₹{amount}"
                buttons.append(btn(label, callback_data=f"pm|{method}|{days}"))
        return [buttons[i:i + 2] for i in range(0, len(buttons), 2)]

    async def method_view(method: str) -> tuple[str, InlineKeyboardMarkup]:
        back = [btn(script.BTN_BACK, callback_data="pm|buy")]
        if method == "stars":
            return script.STARS_PAGE_TXT, InlineKeyboardMarkup(plan_rows("stars") + [back])
        ready = await upi_ready()
        text = script.UPI_PAGE_TXT.format(
            upi_id=f"<code>{html.escape(cfg.upi_id)}</code>" if cfg.upi_id else script.NOT_NOW,
            qr=script.QR_READY if await qr_photo() else script.NOT_NOW,
            hint=script.UPI_PICK_HINT if ready else "")
        return text.replace("\n\n</b>", "</b>"), InlineKeyboardMarkup(
            (plan_rows("upi") if ready else []) + screenshot_row() + [back])

    async def show(cq, text: str, markup) -> None:
        """Change the page in place (the start picture stays); else send it."""
        await cq.answer()
        try:
            if cq.message.photo:
                await cq.message.edit_caption(text, reply_markup=markup, parse_mode=_HTML)
            else:
                await cq.message.edit_text(text, reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            if type(exc).__name__ != "MessageNotModified":
                await dm(cq.from_user.id, text, reply_markup=markup)

    async def show_plans(user_id: int) -> None:
        if not ctx.flags.premium:
            return await dm(user_id, script.PREMIUM_OFF_TXT)
        name = await ctx.users.name(user_id)
        text, markup = main_view(_mention(user_id, name))
        await dm(user_id, text, reply_markup=markup)
        await log_check(user_id, name)

    @app.on_message(filters.private & filters.command(["plan", "premium"]))
    async def plan_cmd(client, message):
        await show_plans(message.chat.id)

    @app.on_message(filters.private & filters.command("myplan"))
    async def myplan(client, message):
        exp = await ctx.premium.expiry(message.chat.id, fresh=True)
        if exp and await ctx.premium.is_active(message.chat.id):
            text = script.MYPLAN_ACTIVE.format(until=_until(exp))
        else:
            text = script.MYPLAN_NONE
        await message.reply_text(text, parse_mode=_HTML)

    @app.on_callback_query(filters.regex(r"^pm\|"))
    async def pm_cb(client, cq):
        parts = cq.data.split("|")
        user_id = cq.from_user.id
        if not ctx.flags.premium:
            return await cq.answer(script.PREMIUM_OFF_ALRT, show_alert=True)
        action = parts[1]
        if action == "plans":                 # from search results: a new message
            await cq.answer()
            return await show_plans(user_id)
        if action in ("main", "back"):
            await show(cq, *main_view(_mention(user_id, cq.from_user.first_name or "")))
            if action == "main":              # opened from the start menu, not a Back tap
                await log_check(user_id, cq.from_user.first_name or "")
            return
        if action == "buy":
            return await show(cq, *buy_view())
        if action == "refer":
            if not ctx.flags.referrals:
                return await cq.answer("ʀᴇꜰᴇʀʀᴀʟꜱ ᴀʀᴇ ᴏꜰꜰ ʀɪɢʜᴛ ɴᴏᴡ.", show_alert=True)
            count = await ctx.referrals.count(user_id)
            text = script.REFER_TXT.format(
                link=start_link(ctx.bot_username, "r", str(user_id)), target=cfg.referral_target,
                days=cfg.referral_reward_days, count=count,
                next=(count // cfg.referral_target + 1) * cfg.referral_target)
            return await show(cq, text, InlineKeyboardMarkup(
                [[btn(script.BTN_BACK, callback_data="pm|back")]]))
        if action == "trial":
            if await ctx.premium.is_active(user_id):
                return await cq.answer(script.TRIAL_ACTIVE_ALRT, show_alert=True)
            if not await ctx.premium.trial(user_id, 5, cfg.reminder_days):
                return await cq.answer(script.TRIAL_DONE_ALRT, show_alert=True)
            await cq.answer()
            return await dm(user_id, script.TRIAL_OK_TXT)
        if len(parts) == 2 and action in ("stars", "upi"):
            return await show(cq, *await method_view(action))
        days = int(parts[2])
        if days not in plans:
            return await cq.answer(script.PLAN_GONE_ALRT, show_alert=True)
        inr, stars = plans[days]
        if action == "upi":
            if not (inr and await upi_ready()):
                return await cq.answer(script.UPI_OFF_ALRT, show_alert=True)
            pid = await ctx.payments.create(user_id, days, inr, "upi")
            awaiting[user_id] = (pid, time.monotonic() + _PROOF_WINDOW)
            photo = await qr_photo()
            upi_line = (script.UPI_ID_LINE.format(upi_id=html.escape(cfg.upi_id)) if cfg.upi_id else "")
            caption = script.PREMIUM_UPI_TEXT.format(amount=inr, days=days, upi_line=upi_line)
            proof_markup = InlineKeyboardMarkup(screenshot_row()) if cfg.owner_url else None
            await cq.answer()
            try:
                if photo:
                    return await ctx.sender.call(user_id, client.send_photo, user_id, photo,
                                                 caption=caption, parse_mode=_HTML,
                                                 reply_markup=proof_markup)
            except Exception:  # unusable QR image: fall back to text
                log.info("UPI QR could not be sent", exc_info=True)
            return await dm(user_id, caption, reply_markup=proof_markup)
        if action == "stars":
            if not (stars and ctx.flags.premium_stars):
                return await cq.answer(script.STARS_OFF_ALRT, show_alert=True)
            await cq.answer()
            try:
                await ctx.sender.call(
                    user_id, client.send_invoice, chat_id=user_id, title=script.STARS_TITLE.format(days=days),
                    description=script.STARS_DESC.format(days=days), payload=f"premium_{days}",
                    currency="XTR", prices=[LabeledPrice(label=script.STARS_TITLE.format(days=days), amount=stars)])
            except Exception as exc:
                log.warning("invoice failed: %r", exc)
                await dm(user_id, script.STARS_FAILED_TXT)

    # ------------------------------------------------------------- UPI proofs
    async def _awaiting_proof(_, __, message) -> bool:
        item = awaiting.get(message.from_user.id) if message.from_user else None
        return bool(item and item[1] > time.monotonic())

    @app.on_message(filters.private & filters.photo & filters.create(_awaiting_proof))
    async def proof(client, message):
        user = message.from_user
        pid, _ = awaiting.pop(user.id)
        payment = await ctx.payments.get(pid)
        if payment is None:
            return
        markup = InlineKeyboardMarkup([[btn(script.BTN_APPROVE, style="success", callback_data=f"pa|{pid}|ok"),
                                        btn(script.BTN_REJECT, style="danger", callback_data=f"pa|{pid}|no")]])
        chat = cfg.premium_log_channel or cfg.log_channel
        try:
            await ctx.sender.call(
                chat, client.send_photo, chat, message.photo.file_id,
                caption=script.PROOF_ADMIN_TXT.format(
                    mention=_mention(user.id, user.first_name), user_id=user.id,
                    days=payment["days"], amount=payment["amount"]), reply_markup=markup,
                parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not forward payment proof: %r", exc)
            return await message.reply_text(script.PROOF_FAILED_TXT, parse_mode=_HTML)
        await message.reply_text(script.PROOF_RECEIVED_TXT, parse_mode=_HTML)

    @app.on_callback_query(filters.regex(r"^pa\|"))
    async def review(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        _, pid, verdict = cq.data.split("|")
        approve = verdict == "ok"
        payment = await ctx.payments.set_status(pid, "approved" if approve else "rejected",
                                                decided_by=cq.from_user.id)
        if payment is None:
            return await cq.answer(script.HANDLED_ALRT, show_alert=True)
        who = html.escape(cq.from_user.first_name or "admin")
        if approve:
            exp = await activate(payment["user_id"], payment["days"], "UPI")
            await dm(payment["user_id"], script.PAYMENT_APPROVED_TXT.format(until=_until(exp)))
            note = script.APPROVED_BY.format(who=who)
        else:
            await dm(payment["user_id"], script.PAYMENT_REJECTED_TXT)
            note = script.REJECTED_BY.format(who=who)
        try:
            await cq.message.edit_caption(f"{cq.message.caption.html}\n\n{note}", parse_mode=_HTML)
        except Exception:
            pass
        await cq.answer(script.DONE_ALRT)

    @app.on_message(filters.private & filters.command("setqr") & admin)
    async def setqr(client, message):
        reply = message.reply_to_message
        src = message if message.photo else (reply if reply is not None and reply.photo else None)
        if src is None:
            return await message.reply_text(script.SETQR_USAGE)
        await ctx.pool.primary.settings.update_one({"_id": "upi_qr"}, {"$set": {"photo_id": src.photo.file_id}},
                                                   upsert=True)
        await message.reply_text(script.SETQR_DONE)

    # ------------------------------------------------------------------ Stars
    @app.on_pre_checkout_query()
    async def pre_checkout(client, query):
        days = int(query.payload.split("_")[1]) if query.payload.startswith("premium_") else 0
        if days in plans and plans[days][1] and ctx.flags.premium and ctx.flags.premium_stars:
            await query.answer(ok=True)
        else:
            await query.answer(ok=False, error_message=script.STARS_PLAN_GONE)

    @app.on_message(filters.successful_payment)
    async def paid(client, message):
        sp = message.successful_payment
        user = message.from_user
        if not sp.invoice_payload.startswith("premium_"):
            return
        days = int(sp.invoice_payload.split("_")[1])
        await ctx.payments.record_paid(user.id, days, int(sp.total_amount), sp.telegram_payment_charge_id)
        exp = await activate(user.id, days, f"Stars ⭐{sp.total_amount}", user.first_name or "")
        await message.reply_text(script.STARS_THANKS_TXT.format(until=_until(exp)), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("paysupport"))
    async def paysupport(client, message):
        await message.reply_text(script.PAYSUPPORT_TXT.format(user_id=message.from_user.id), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("refund") & admin)
    async def refund(client, message):
        try:
            user_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.REFUND_USAGE, parse_mode=_HTML)
        payment = await ctx.payments.last_paid_stars(user_id)
        fn = getattr(client, "refund_star_payment", None)
        if payment is None:
            return await message.reply_text(script.REFUND_NONE)
        if fn is None:
            return await message.reply_text(script.REFUND_UNSUPPORTED)
        try:
            await fn(user_id, payment["charge_id"])
        except Exception as exc:
            return await message.reply_text(script.REFUND_FAILED.format(error=html.escape(type(exc).__name__)))
        await ctx.payments.mark_refunded(payment["_id"])
        await ctx.premium.revoke(user_id)
        await message.reply_text(script.REFUND_DONE)

    # --------------------------------------------------------- referrals, codes
    async def on_referral(client, new_user_id: int, raw: str) -> None:
        if not (ctx.flags.referrals and ctx.flags.premium) or not raw.isdigit():
            return
        referrer = int(raw)
        if referrer == new_user_id or referrer in ctx.banned or not await ctx.users.exists(referrer):
            return
        if not await ctx.users.set_referrer(new_user_id, referrer):
            return
        total, earned = await ctx.referrals.credit(referrer, cfg.referral_target)
        if earned:
            days = earned * cfg.referral_reward_days
            exp = await activate(referrer, days, "referrals")
            await dm(referrer, script.REFER_REWARD_TXT.format(total=total, days=days, until=_until(exp)))

    ctx.on_referral = on_referral

    @app.on_message(filters.private & filters.command("refer"))
    async def refer(client, message):
        if not (ctx.flags.referrals and ctx.flags.premium):
            return await message.reply_text(script.REFER_OFF_TXT, parse_mode=_HTML)
        uid = message.from_user.id
        count = await ctx.referrals.count(uid)
        await message.reply_text(script.REFER_TXT.format(
            link=start_link(ctx.bot_username, "r", str(uid)), target=cfg.referral_target,
            days=cfg.referral_reward_days, count=count,
            next=(count // cfg.referral_target + 1) * cfg.referral_target), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("redeem"))
    async def redeem(client, message):
        user = message.from_user
        if not (ctx.flags.redeem_codes and ctx.flags.premium):
            return await message.reply_text(script.REDEEM_OFF_TXT, parse_mode=_HTML)
        if len(message.command) < 2:
            return await message.reply_text(script.REDEEM_USAGE, parse_mode=_HTML)
        now = time.monotonic()
        tries = [t for t in redeem_fails.get(user.id, []) if now - t < _REDEEM_WINDOW]
        if len(tries) >= _REDEEM_TRIES:
            return await message.reply_text(script.REDEEM_LIMIT_TXT, parse_mode=_HTML)
        doc = await ctx.codes.redeem(message.command[1].strip().upper(), user.id)
        if doc is None:
            redeem_fails[user.id] = tries + [now]
            if len(redeem_fails) > 5000:
                redeem_fails.clear()
            return await message.reply_text(script.REDEEM_BAD_TXT, parse_mode=_HTML)
        exp = await activate(user.id, doc["days"], f"code {doc['_id']}", user.first_name or "")
        await message.reply_text(script.REDEEM_OK_TXT.format(until=_until(exp)), parse_mode=_HTML)

    @app.on_message(filters.private & filters.command("gencode") & admin)
    async def gencode(client, message):
        try:
            days = int(message.command[1])
            count = min(int(message.command[2]), 20) if len(message.command) > 2 else 1
        except (IndexError, ValueError):
            return await message.reply_text(script.GENCODE_USAGE, parse_mode=_HTML)
        if days < 1 or count < 1:
            return await message.reply_text(script.GENCODE_MIN)
        codes = await ctx.codes.create(days, count)
        await message.reply_text(script.GENCODE_TXT.format(
            days=days, codes="\n".join(f"<code>{c}</code>" for c in codes)), parse_mode=_HTML)

    # ------------------------------------------------------------ admin tools
    @app.on_message(filters.private & filters.command("addpremium") & admin)
    async def addpremium(client, message):
        try:
            user_id, days = int(message.command[1]), int(message.command[2])
        except (IndexError, ValueError):
            return await message.reply_text(script.ADDPREMIUM_USAGE, parse_mode=_HTML)
        exp = await activate(user_id, days, f"admin {message.from_user.id}")
        await dm(user_id, script.ADDPREMIUM_USER.format(until=_until(exp)))
        await message.reply_text(script.ADDPREMIUM_DONE.format(until=_until(exp)))

    @app.on_message(filters.private & filters.command("removepremium") & admin)
    async def removepremium(client, message):
        try:
            user_id = int(message.command[1])
        except (IndexError, ValueError):
            return await message.reply_text(script.REMOVEPREMIUM_USAGE, parse_mode=_HTML)
        await message.reply_text(script.REMOVEPREMIUM_DONE if await ctx.premium.revoke(user_id)
                                 else script.REMOVEPREMIUM_NONE)

    @app.on_message(filters.private & filters.command("premiumusers") & admin)
    async def premiumusers(client, message):
        rows = await ctx.premium.active(40)
        lines = [script.PREMIUM_USERS_LINE.format(user_id=r["_id"], until=_until(r["expires_at"])) for r in rows]
        await message.reply_text(script.PREMIUM_USERS_TXT.format(
            count=await ctx.premium.count_active(), lines="\n".join(lines) or script.NONE), parse_mode=_HTML)


class PremiumWatcher:
    """Hourly: reminders before expiry and a notice when premium ends."""

    def __init__(self, ctx: AppContext, client) -> None:
        self.ctx, self.client = ctx, client

    async def run(self) -> None:
        await asyncio.sleep(60)
        while True:
            try:
                if self.ctx.flags.premium and self.ctx.flags.expiry_reminders:
                    await self.tick()
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("premium watcher failed")
            await asyncio.sleep(3600)

    async def _log(self, text: str) -> None:
        chat = self.ctx.cfg.premium_log_channel or self.ctx.cfg.log_channel
        try:
            await self.ctx.sender.call(chat, self.client.send_message, chat, text, parse_mode=_HTML)
        except Exception as exc:
            log.warning("could not write to the premium log: %r", exc)

    async def _dm(self, user_id: int, text: str) -> None:
        markup = InlineKeyboardMarkup([[btn(script.BTN_RENEW, callback_data="pm|plans")]])
        try:
            await self.ctx.sender.call(user_id, self.client.send_message, user_id, text,
                                       reply_markup=markup, parse_mode=_HTML)
        except Exception as exc:
            log.info("reminder to %s failed: %s", user_id, type(exc).__name__)

    async def tick(self) -> None:
        days_cfg = self.ctx.cfg.reminder_days
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for day in sorted(days_cfg):
            for row in await self.ctx.premium.due_reminders(day):
                left = fmt_duration(int((row["expires_at"] - now).total_seconds()))
                await self._dm(row["_id"], script.PREMIUM_REMINDER_TXT.format(left=left))
                await self.ctx.premium.mark_reminded(row["_id"], day, days_cfg)
        for row in await self.ctx.premium.due_expired():
            who = _mention(row["_id"], await self.ctx.users.name(row["_id"]))
            await self._dm(row["_id"], script.PREMIUM_END_TEXT.format(name=who))
            await self._log(script.PREMIUM_EXPIRE_LOG.format(mention=who, user_id=row["_id"]))
            await self.ctx.premium.mark_expired(row["_id"])
