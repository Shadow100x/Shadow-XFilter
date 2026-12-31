"""Owner settings menu (/botsettings) and maintenance mode."""
from __future__ import annotations

import html
import time

from pyrogram import enums, filters

from bot.services.chat import ui
from bot.services.chat.fonts import label as font_label
from bot.context import AppContext
from bot.services.core.flags import TOGGLES
from bot.services.chat.richui import Button, Page, edit_page, send_page
from bot.Script import script


def register(app, ctx: AppContext) -> None:
    admin = filters.user(list(ctx.cfg.admin_ids))
    last_notice: dict[int, float] = {}

    def panel() -> Page:
        page = Page()
        page.title(script.BOTSETTINGS_TITLE)
        page.quote(script.BOTSETTINGS_TXT)
        rows = []
        for key, (label, kind) in TOGGLES.items():
            value = getattr(ctx.flags, key)
            data = f"bs|{key}"
            if kind == "bool":
                button = Button(script.STATE_ON if value else script.STATE_OFF, data,
                                "success" if value else "danger")
            else:
                button = Button(font_label(value) if key == "result_font" else str(value),
                                data, "primary")
            rows.append([label, button])
        page.table([script.COL_MODULE, script.COL_STATE], rows)
        page.buttons(Button(script.BTN_CLOSE, "close|0", "danger"))
        return page

    @app.on_message(filters.private & filters.command("botsettings") & admin)
    async def open_panel(client, message):
        await send_page(ctx, client, message.chat.id, panel())

    @app.on_callback_query(filters.regex(r"^bs\|"))
    async def toggle(client, cq):
        if not ctx.is_admin(cq.from_user.id):
            return await cq.answer(script.OWNER_ONLY_ALRT, show_alert=True)
        key = cq.data.split("|", 1)[1]
        if key not in TOGGLES:
            return await cq.answer()
        value = ctx.flags.toggled(key)
        ctx.flags.set(key, value)
        await ctx.flags_repo.set(key, value)
        if key == "colored_buttons":
            ui.configure(value)
        elif key == "landscape_poster":
            ctx.posters.landscape = value
        elif key in ("link_results", "button_mode", "top_poster"):
            ctx.chats.set_default(key, value)
        elif key == "result_font":
            ctx.chats.set_default("font", value)
        elif key == "digest_default":
            ctx.chats.set_default("digest", value)
        elif key == "latest_default":
            ctx.chats.set_default("latest_digest", value)
        elif key == "release_default":
            ctx.chats.set_default("release_digest", value)
        if key in ("button_mode", "link_results") and value:     # only one layout can be on
            other = "link_results" if key == "button_mode" else "button_mode"
            ctx.flags.set(other, False)
            await ctx.flags_repo.set(other, False)
            ctx.chats.set_default(other, False)
        await edit_page(ctx, cq.message, panel())
        await cq.answer(script.SAVED_ALRT)

    # ---------------------------------------------------------------- maintenance
    def _should_notify(chat_id: int, gap: float) -> bool:
        now = time.monotonic()
        if now - last_notice.get(chat_id, -1e9) < gap:
            return False
        if len(last_notice) > 5000:
            last_notice.clear()
        last_notice[chat_id] = now
        return True

    @app.on_message((filters.private | filters.group) & filters.text & filters.incoming
                    & ~filters.bot, group=-1)
    async def maintenance_gate(client, message):
        if not ctx.flags.maintenance:
            return
        user = message.from_user
        if user is None or ctx.is_admin(user.id):
            return
        private = message.chat.type == enums.ChatType.PRIVATE
        if not private and message.chat.id not in ctx.approved:
            return                               # groups we don't serve stay silent
        if _should_notify(message.chat.id, 15 if private else 60):
            sent = await ctx.sender.call(
                message.chat.id, message.reply_text,
                script.MAINTENANCE_TXT.format(name=html.escape(user.first_name or "")),
                parse_mode=enums.ParseMode.HTML)
            if not private:
                await ctx.scheduler.schedule(message.chat.id, [sent.id], 30)
        message.stop_propagation()

    @app.on_callback_query(group=-1)
    async def maintenance_buttons(client, cq):
        if ctx.flags.maintenance and not ctx.is_admin(cq.from_user.id):
            await cq.answer(script.MAINTENANCE_ALRT, show_alert=True)
            cq.stop_propagation()
