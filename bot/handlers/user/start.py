"""/start (welcome and file deep links) and /help."""
from __future__ import annotations

import html

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup, InputMediaPhoto

from bot.context import AppContext
from bot.services.chat.newuser import log_new_user

_HTML = enums.ParseMode.HTML
from bot.handlers.user.delivery import deliver
from bot.services.chat.format import mention
from bot.services.chat.ui import btn
from bot.handlers.admin.texts import block_view, send_block
from bot.Script import script
from bot.services.chat.richui import edit_page, send_page
from bot.handlers.user.help import menu_page

def register(app, ctx: AppContext) -> None:
    @app.on_message(filters.private & filters.command("start"))
    async def start(client, message):
        user = message.from_user
        if user is None:
            return
        if user.id in ctx.banned:
            return await ctx.sender.call(message.chat.id, message.reply_text,
                                         script.BANNED_TXT, parse_mode=_HTML)
        is_new = await ctx.users.add(user.id, user.first_name or "")
        if is_new:
            await log_new_user(ctx, client, user)
        payload = message.command[1] if len(message.command) > 1 else ""
        if payload.startswith("r_") and is_new and ctx.on_referral is not None:
            await ctx.on_referral(client, user.id, payload[2:])
            payload = ""
        if payload.startswith("f_"):
            return await deliver(ctx, client, user.id, payload[2:])
        if payload.startswith("v_") and ctx.verify_start is not None:
            return await ctx.verify_start(client, user.id, payload[2:])
        if payload.startswith("n_"):                 # "request" link in a releases list
            link = await ctx.links.get(payload[2:])
            if link is None:
                return await ctx.sender.call(message.chat.id, message.reply_text,
                                             script.LINK_EXPIRED_TXT, parse_mode=_HTML)
            if ctx.record_request is None or not ctx.flags.record_requests:
                return await ctx.sender.call(message.chat.id, message.reply_text,
                                             script.REQUESTS_OFF_TXT, parse_mode=_HTML)
            await ctx.record_request(user, message.chat, link["title"], link["tokens"], explicit=True)
            return await ctx.sender.call(
                message.chat.id, message.reply_text,
                script.REQUEST_SENT_TXT.format(query=html.escape(link["title"])), parse_mode=_HTML)
        if payload.startswith("s_"):
            link = await ctx.links.get(payload[2:])
            if link is None or ctx.title_results is None:
                return await ctx.sender.call(
                    message.chat.id, message.reply_text,
                    script.LINK_EXPIRED_TXT, parse_mode=_HTML)
            return await ctx.title_results(client, user.id, link["title"], link["tokens"])
        name = mention(user.id, user.first_name)
        await send_block(ctx, client, message.chat.id, "welcome", name)

    def _back_markup() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([[btn(script.BTN_BACK, callback_data="st|home"),
                                      btn(script.BTN_CLOSE, style="danger", callback_data="close|0")]])

    async def _swap(cq, text: str, markup) -> None:
        msg = cq.message
        if msg.photo:
            await ctx.sender.edit(msg.chat.id, msg.edit_caption, text,
                                  reply_markup=markup, parse_mode=_HTML)
        else:
            await ctx.sender.edit(msg.chat.id, msg.edit_text, text, reply_markup=markup, parse_mode=_HTML)

    async def _top_text() -> str:
        parts = [script.TOP_HEADER]
        for label, series in ((script.TOP_MOVIES, False), (script.TOP_SERIES, True)):
            rows = (await ctx.top_lists.entries(series, "weekly"))[:5]
            lines = [f"{i}. {html.escape(r['title'])}" + (f" ({r['year']})" if r.get("year") else "")
                     for i, r in enumerate(rows, 1)]
            parts.append(f"\n<b>{label}</b>\n" + ("\n".join(lines) or script.NOTHING_YET))
        return "\n".join(parts)

    @app.on_callback_query(filters.regex(r"^st\|"))
    async def start_buttons(client, cq):
        action = cq.data.split("|")[1]
        name = mention(cq.from_user.id, cq.from_user.first_name)
        if action == "home":
            text, markup, photo = block_view(ctx, "welcome", name)
            if photo and cq.message.photo:       # a fresh wallpaper, as before
                try:
                    await ctx.sender.edit(cq.message.chat.id, cq.message.edit_media,
                                          InputMediaPhoto(photo, caption=text, parse_mode=_HTML),
                                          reply_markup=markup)
                    return await cq.answer()
                except Exception:                # picture unusable: change the text only
                    pass
        elif action == "about":
            text, markup, _ = block_view(ctx, "about", name)
        elif action == "help":
            page = menu_page(cq.from_user.id, ctx.is_admin(cq.from_user.id))
            if cq.message.photo:                 # a photo can't turn into a menu: send a new one
                await send_page(ctx, client, cq.message.chat.id, page)
            else:
                await edit_page(ctx, cq.message, page)
            return await cq.answer()
        elif action == "disclaimer":
            text, markup = script.DISCLAIMER_TXT, _back_markup()
        elif action == "source":
            text = script.SOURCE_TXT
            markup = InlineKeyboardMarkup(
                [[btn(script.BTN_REPO, url=ctx.cfg.source_url),
                  btn(script.BTN_BACK, callback_data="st|about")]])
        elif action == "top":
            await cq.answer(script.TOP_ALRT_MSG)
            text, markup = await _top_text(), _back_markup()
        else:
            return await cq.answer()
        try:
            await _swap(cq, text, markup)
        except Exception:  # "message is not modified" etc.
            pass
        if action != "top":                      # "top" was already answered above
            await cq.answer()
