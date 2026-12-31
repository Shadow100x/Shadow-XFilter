"""/settings: per-group options for chat admins, shown as a table."""
from __future__ import annotations

from pyrogram import filters

from bot.context import AppContext
from bot.handlers.common import is_chat_admin
from bot.services.chat.format import fmt_duration
from bot.services.chat.fonts import FONTS, label as font_label
from bot.services.chat.richui import Button, Page, edit_page, send_page
from bot.Script import script

_DELAYS = (0, 60, 300, 600)
_DIGESTS = ("off", "daily", "weekly", "monthly")
_LAYOUTS = {"button_mode": "link_results", "link_results": "button_mode"}   # only one can be on


def _state(on: bool, data: str) -> Button:
    return Button(script.STATE_ON if on else script.STATE_OFF, data, "success" if on else "danger")


def settings_page(chat_id: int, s: dict) -> Page:
    page = Page()
    page.title(script.SETTINGS_TITLE)
    rows = []
    for key, label in script.SETTING_LABELS.items():
        data = f"gs|{chat_id}|{key}"
        if key == "auto_delete":
            value = fmt_duration(s[key]) if s[key] else script.OFF
            rows.append([label, value, Button("↻", data, "primary")])
        elif key == "font":
            rows.append([label, font_label(s[key]), Button("↻", data, "primary")])
        elif key in ("digest", "latest_digest", "release_digest"):
            rows.append([label, s[key], Button("↻", data, "primary")])
        else:
            rows.append([label, _state(bool(s[key]), data), ""])
    page.table([script.COL_SETTING, script.COL_VALUE, script.COL_ACTION], rows)
    page.buttons(Button(script.BTN_CLOSE, "close|0", "danger"))
    return page


def register(app, ctx: AppContext) -> None:
    @app.on_message(filters.group & filters.command("settings"))
    async def settings(client, message):
        user = message.from_user
        if user is None or message.chat.id not in ctx.approved:
            return
        if not await is_chat_admin(ctx, client, message.chat.id, user.id):
            return
        page = settings_page(message.chat.id, await ctx.chats.settings(message.chat.id))
        sent = await send_page(ctx, client, message.chat.id, page)
        await ctx.scheduler.schedule(message.chat.id, [sent.id, message.id], 300)

    @app.on_callback_query(filters.regex(r"^gs\|"))
    async def toggle(client, cq):
        _, raw, key = cq.data.split("|")
        chat_id = int(raw)
        if not await is_chat_admin(ctx, client, chat_id, cq.from_user.id):
            return await cq.answer(script.NT_ADMIN_ALRT_TXT, show_alert=True)
        if key not in script.SETTING_LABELS:
            return await cq.answer()
        current = (await ctx.chats.settings(chat_id))[key]
        if key in ("digest", "latest_digest", "release_digest"):
            nxt = _DIGESTS[(_DIGESTS.index(current) + 1) % len(_DIGESTS)] if current in _DIGESTS else "off"
        elif key == "font":
            nxt = FONTS[(FONTS.index(current) + 1) % len(FONTS)] if current in FONTS else FONTS[0]
        elif key == "auto_delete":
            nxt = _DELAYS[(_DELAYS.index(current) + 1) % len(_DELAYS)] if current in _DELAYS else _DELAYS[0]
        else:
            nxt = not current
        await ctx.chats.set_setting(chat_id, key, nxt)
        if nxt and key in _LAYOUTS:
            await ctx.chats.set_setting(chat_id, _LAYOUTS[key], False)
        await edit_page(ctx, cq.message, settings_page(chat_id, await ctx.chats.settings(chat_id)))
        await cq.answer(script.SAVED_ALRT)
