"""Owner-editable Welcome and About messages, with optional photo and URL buttons."""
from __future__ import annotations

import html
import random
import string
from datetime import datetime
from zoneinfo import ZoneInfo

from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardMarkup

from bot.context import AppContext
from bot.services.chat.format import greeting
from bot.services.chat.ui import btn
from bot.Script import script

_HTML = enums.ParseMode.HTML
KINDS = ("welcome", "about")


def _markup(buttons: list[list[str]] | None):
    if not buttons:
        return None
    return InlineKeyboardMarkup([[btn(label, url=url)] for label, url in buttons])


def pick_pic(pics: tuple[str, ...], pics_url: tuple[str, ...] = ()) -> str | None:
    """One picture is always used; otherwise a new one from PICS_URL, else one of PICS.

    "?r=" is appended even when the link already has a query, on purpose: the image
    service then returns the same kind of pictures as the previous bot did.
    """
    if len(pics) == 1:
        return pics[0]
    if pics_url:
        number = "".join(random.choices(string.ascii_letters + string.digits, k=6))
        return f"{random.choice(pics_url)}?r={number}"
    return random.choice(pics) if pics else None


def home_markup(ctx: AppContext, custom: list[list[str]] | None = None) -> InlineKeyboardMarkup:
    """Start menu buttons plus the owner's own URL buttons."""
    rows = [[btn(script.BTN_ADD_GROUP, style="primary",
                 url=f"https://t.me/{ctx.bot_username}?startgroup=true")]]
    group = ctx.cfg.group_url
    if group:
        rows.append([btn(script.BTN_SEARCH, style="success", url=group)])
    rows.append([btn(script.BTN_HELP, callback_data="st|help"), btn(script.BTN_ABOUT, callback_data="st|about")])
    rows.append([btn(script.BTN_TOP, callback_data="st|top"),
                 btn(script.BTN_UPGRADE, callback_data="pm|main")])
    # an owner-added button that repeats the search group link is not shown twice
    same = (group or "").rstrip("/").lower()
    rows += [[btn(label, url=url)] for label, url in custom or []
             if url.rstrip("/").lower() != same]
    return InlineKeyboardMarkup(rows)


def default_text(ctx: AppContext, kind: str, name: str) -> str:
    bot_name = html.escape(ctx.bot_name or ctx.bot_username)
    if kind == "about":
        return script.ABOUT_TXT.format(username=ctx.bot_username, bot_name=bot_name,
                                       owner_url=html.escape(ctx.cfg.owner_url),
                                       owner_name=html.escape(ctx.cfg.owner_name))
    if ctx.cfg.welcome_text:                       # WELCOME_TEXT env var
        return ctx.cfg.welcome_text
    hour = datetime.now(ZoneInfo(ctx.cfg.timezone)).hour
    return script.START_TXT.format(name=name, greeting=greeting(hour),
                                   username=ctx.bot_username, bot_name=bot_name)


def block_view(ctx: AppContext, kind: str, name: str = "") -> tuple[str, InlineKeyboardMarkup, str | None]:
    """(text, buttons, image) of the welcome/about message: owner-edited, else the default."""
    block = ctx.texts.get(kind) or {}
    text = (block.get("text") or default_text(ctx, kind, name)).replace("{name}", name)
    photo = block.get("photo_id") or pick_pic(ctx.cfg.pics, ctx.cfg.pics_url)
    if kind == "welcome":
        markup = home_markup(ctx, block.get("buttons"))
    else:
        rows = [[btn(label, url=url)] for label, url in block.get("buttons") or []]
        social = [btn(label, url=url) for label, url in (
            (script.BTN_UPDATES, ctx.cfg.updates_url), (script.BTN_SUPPORT, ctx.cfg.support_url)) if url]
        follow = [btn(label, url=url) for label, url in (
            (script.BTN_INSTAGRAM, ctx.cfg.instagram_url), (script.BTN_YOUTUBE, ctx.cfg.youtube_url)) if url]
        rows += [row for row in (social, follow) if row]
        if ctx.cfg.source_url:
            rows.insert(0, [btn(script.BTN_SOURCE, callback_data="st|source")])
        rows.append([btn(script.BTN_DISCLAIMER, callback_data="st|disclaimer")])
        rows.append([btn(script.BTN_BACK, callback_data="st|home"),
                     btn(script.BTN_CLOSE, style="danger", callback_data="close|0")])
        markup = InlineKeyboardMarkup(rows)
    return text, markup, photo


async def send_block(ctx: AppContext, client, chat_id: int, kind: str, name: str = "") -> None:
    """Send the welcome/about message with a random image."""
    text, markup, photo = block_view(ctx, kind, name)
    if photo:
        try:
            await ctx.sender.call(chat_id, client.send_photo, chat_id, photo,
                                  caption=text, reply_markup=markup, parse_mode=_HTML)
            return
        except Exception:  # send the text alone
            pass
    await ctx.sender.call(chat_id, client.send_message, chat_id, text, reply_markup=markup,
                          parse_mode=_HTML)


def register(app, ctx: AppContext) -> None:
    owner = filters.user(list(ctx.cfg.admin_ids))

    async def _save(kind: str, block: dict | None) -> None:
        await ctx.texts_repo.set(kind, block)
        if block is None:
            ctx.texts.pop(kind, None)
        else:
            ctx.texts[kind] = block

    def _photo(message) -> str | None:
        for m in (message, message.reply_to_message):
            if m is not None and m.photo is not None:
                return m.photo.file_id
        return None

    async def _set(message, kind: str) -> None:
        parts = (message.text or message.caption or "").split(None, 1)
        reply = message.reply_to_message
        body = parts[1] if len(parts) > 1 else ""
        if reply is not None and not body:
            src = reply.caption if reply.photo else reply.text
            body = src.html if src else ""
        if not body:
            return await message.reply_text(
                script.SET_USAGE.format(kind=kind), parse_mode=_HTML)
        old = ctx.texts.get(kind) or {}
        await _save(kind, {"text": body, "photo_id": _photo(message) or old.get("photo_id"),
                           "buttons": old.get("buttons", [])})
        await message.reply_text(script.BLOCK_SAVED.format(kind=kind))
        await send_block(ctx, app, message.chat.id, kind, html.escape(message.from_user.first_name or ""))

    @app.on_message(filters.private & filters.command("setwelcome") & owner)
    async def set_welcome(client, message):
        await _set(message, "welcome")

    @app.on_message(filters.private & filters.command("setabout") & owner)
    async def set_about(client, message):
        await _set(message, "about")

    @app.on_message(filters.private & filters.command("addbutton") & owner)
    async def add_button(client, message):
        args = message.text.split(None, 2)
        if len(args) < 3 or args[1].lower() not in KINDS or "|" not in args[2]:
            return await message.reply_text(script.ADDBUTTON_USAGE, parse_mode=_HTML)
        label, url = (x.strip() for x in args[2].split("|", 1))
        if not label or not url.startswith(("http://", "https://", "tg://")):
            return await message.reply_text(script.ADDBUTTON_URL)
        args[1] = args[1].lower()
        block = dict(ctx.texts.get(args[1]) or {})
        block["buttons"] = (block.get("buttons") or []) + [[label[:40], url]]
        await _save(args[1], block)
        await message.reply_text(script.BUTTON_ADDED)

    @app.on_message(filters.private & filters.command(["delbuttons", "resetwelcome", "resetabout"]) & owner)
    async def reset(client, message):
        cmd = message.command[0]
        if cmd == "delbuttons":
            kind = message.command[1].lower() if len(message.command) > 1 else ""
            if kind not in KINDS:
                return await message.reply_text(script.DELBUTTONS_USAGE, parse_mode=_HTML)
            if kind in ctx.texts:
                await _save(kind, {**ctx.texts[kind], "buttons": []})
            return await message.reply_text(script.BUTTONS_REMOVED)
        await _save(cmd.replace("reset", ""), None)
        await message.reply_text(script.RESET_DONE)

    @app.on_message(filters.private & filters.command("about"))
    async def about(client, message):
        await send_block(ctx, client, message.chat.id, "about", html.escape(message.from_user.first_name or ""))
