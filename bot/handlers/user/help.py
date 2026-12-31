"""/help: a menu of modules for users and admins. /admin_cmds: every admin command by category."""
from __future__ import annotations

import html
from dataclasses import replace

from pyrogram import enums, filters

from bot.context import AppContext
from bot.services.chat.richui import Button, Page, edit_page, send_page
from bot.Script import script

_HTML = enums.ParseMode.HTML
_TABS = {"a": ("u", "g", "m"), "u": ("u",), "g": ("g",), "m": ("m",)}
_AUDIENCE = {"user": "u", "group": "g", "admin": "m"}


def visible(is_admin: bool, tab: str = "a") -> list[tuple]:
    """Help modules this person may see under the selected tab."""
    return [m for m in script.HELP_MODULES
            if m[0] != "premiumadmin"                       # shown inside "premium"
            and (_AUDIENCE[m[2]] in _TABS[tab] or (m[0] == "premium" and tab == "m"))
            and (is_admin or m[2] != "admin")]


def _command_items(commands) -> list[str]:
    return [f"<b>{cmd}</b> – {html.escape(text)}" for cmd, text in commands]


def pack(buttons: list[Button]) -> list[list[Button]]:
    """Even rows of up to three: 4 = 2+2, 5 = 3+2, 6 = 3+3, 7 = 3+2+2."""
    rows = [buttons[i:i + 3] for i in range(0, len(buttons), 3)]
    if len(rows) > 1 and len(rows[-1]) == 1:
        rows[-1].insert(0, rows[-2].pop())
    return rows


def menu_page(owner: int, is_admin: bool, tab: str = "a") -> Page:
    page = Page()
    page.title(script.HELP_MENU_TITLE)
    page.text(script.HELP_MENU_TXT)
    tabs = [("a", script.BTN_TAB_ALL), ("u", script.BTN_TAB_USER), ("g", script.BTN_TAB_GROUP)]
    if is_admin:
        tabs.append(("m", script.BTN_TAB_ADMIN))
    page.buttons(*[Button(("✓ " if t == tab else "") + label, f"h|{owner}|{t}|menu",
                          "primary" if t == tab else None) for t, label in tabs])
    modules = visible(is_admin, tab)
    for section, name in script.HELP_SECTIONS.items():
        rows = [Button(m[3], f"h|{owner}|{tab}|{m[0]}", "success") for m in modules if m[1] == section]
        if not rows:
            continue
        page.head(name)
        if section == "premium":
            rows = [replace(b, style="primary") for b in rows]
        for row in pack(rows):
            page.buttons(*row)
    page.buttons(Button(script.BTN_CLOSE, f"close|{owner}", "danger"))
    return page


def module_page(owner: int, is_admin: bool, tab: str, key: str) -> Page | None:
    modules = visible(is_admin, tab)
    keys = [m[0] for m in modules]
    if key not in keys:
        return None
    i = keys.index(key)
    _, _, _, _, title, summary, commands, details = modules[i]
    page = Page()
    page.title(title)
    page.head(script.HELP_SUMMARY)
    page.text(summary)
    if key == "premium" and is_admin:
        admin_cmds = next(m[6] for m in script.HELP_MODULES if m[0] == "premiumadmin")
        if tab != "m":
            page.head(script.HELP_USER_CMDS)
            page.bullets(_command_items(commands))
        page.head(script.HELP_ADMIN_CMDS)
        page.bullets(_command_items(admin_cmds))
    elif commands:
        page.head(script.HELP_COMMANDS)
        page.bullets(_command_items(commands))
    if details:
        page.head(script.HELP_DETAILS)
        page.quote(details)
    page.buttons(Button(script.BTN_HELP_PREV, f"h|{owner}|{tab}|{keys[i - 1]}"),
                 Button(script.BTN_HELP_MENU, f"h|{owner}|{tab}|menu", "success"),
                 Button(script.BTN_HELP_NEXT, f"h|{owner}|{tab}|{keys[(i + 1) % len(keys)]}"))
    page.buttons(Button(script.BTN_CLOSE, f"close|{owner}", "danger"))
    return page


def admin_commands_text() -> str:
    """Admin commands grouped under the same titles the help menu uses."""
    parts = [script.ADMIN_CMDS_TITLE]
    for section, name in script.HELP_SECTIONS.items():
        commands = [c for m in script.HELP_MODULES if m[1] == section and m[2] == "admin" for c in m[6]]
        if commands:
            parts.append(f"\n<b>{name}</b>\n" + "\n".join(
                f"• {cmd} - <code>{html.escape(text)}</code>" for cmd, text in commands))
    return "\n".join(parts)


def register(app, ctx: AppContext) -> None:
    @app.on_message(filters.command("help") & (filters.private | filters.group))
    async def help_cmd(client, message):
        user, chat = message.from_user, message.chat
        if user is None or user.id in ctx.banned:
            return
        if chat.type != enums.ChatType.PRIVATE and chat.id not in ctx.approved:
            return
        sent = await send_page(ctx, client, chat.id, menu_page(user.id, ctx.is_admin(user.id)))
        if chat.type != enums.ChatType.PRIVATE:          # don't leave menus lying around in groups
            await ctx.scheduler.schedule(chat.id, [sent.id, message.id], 300)

    @app.on_callback_query(filters.regex(r"^h\|"))
    async def help_buttons(client, cq):
        _, owner, tab, key = cq.data.split("|")
        user_id = cq.from_user.id
        if int(owner) != user_id:
            return await cq.answer(script.HELP_NOT_YOURS_ALRT, show_alert=True)
        admin = ctx.is_admin(user_id)
        if tab not in _TABS or (tab == "m" and not admin):
            return await cq.answer()
        page = menu_page(user_id, admin, tab) if key == "menu" else module_page(user_id, admin, tab, key)
        if page is not None:
            await edit_page(ctx, cq.message, page)
        await cq.answer()

    @app.on_message(filters.private & filters.command(["admin_cmds", "admin_cmd"])
                    & filters.user(list(ctx.cfg.admin_ids)))
    async def admin_cmds(client, message):
        await ctx.sender.call(message.chat.id, message.reply_text, admin_commands_text(), parse_mode=_HTML)
