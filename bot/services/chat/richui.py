"""Menus and settings screens: Telegram rich messages with a plain-keyboard fallback.

A page is a list of blocks. It is rendered twice from the same data: as rich HTML
(headings, tables, buttons inside the message) and as an ordinary message with an
inline keyboard, used when rich messages are switched off or rejected.
"""
from __future__ import annotations

import html
import logging
from dataclasses import dataclass, field

from pyrogram import enums
from pyrogram.types import InlineKeyboardMarkup, LinkPreviewOptions

from bot.services.chat.ui import btn

log = logging.getLogger(__name__)
_HTML = enums.ParseMode.HTML
_NO_PREVIEW = LinkPreviewOptions(is_disabled=True)


@dataclass(frozen=True)
class Button:
    label: str
    data: str
    style: str | None = None        # primary | success | danger


@dataclass
class Page:
    """Text arguments are HTML; button labels are plain text."""
    blocks: list[tuple] = field(default_factory=list)

    def title(self, text: str):
        self.blocks.append(("title", text))

    def head(self, text: str):
        self.blocks.append(("head", text))

    def text(self, text: str):
        self.blocks.append(("p", text))

    def bullets(self, items: list[str]):
        self.blocks.append(("list", items))

    def quote(self, text: str):
        self.blocks.append(("quote", text))

    def buttons(self, *row: Button):
        self.blocks.append(("buttons", list(row)))

    def table(self, header: list[str], rows: list[list]):
        """Cells are HTML strings or Buttons."""
        self.blocks.append(("table", header, rows))


def _rich_button(b: Button) -> str:
    style = f' style="{b.style}"' if b.style else ""
    return (f'<tg-button type="callback_data" data="{html.escape(b.data)}"{style}>'
            f'{html.escape(b.label.replace("✖️", "❌"))}</tg-button>')


def render_rich(page: Page) -> str:
    out = []
    for block in page.blocks:
        kind, value = block[0], block[1]
        if kind == "title":
            out.append(f"<h3>{value}</h3>")
        elif kind == "head":
            out.append(f"<h4>{value}</h4>")
        elif kind == "p":
            out.append("<p>" + value.replace("\n", "<br>") + "</p>")
        elif kind == "quote":
            out.append("<blockquote>" + value.replace("\n<blockquote>", "<blockquote>").replace("\n", "<br>")
                       + "</blockquote>")
        elif kind == "list":
            out.append("<ul>" + "".join(f"<li>{item}</li>" for item in value) + "</ul>")
        elif kind == "buttons":
            out.append("<tg-button-row>" + "".join(map(_rich_button, value)) + "</tg-button-row>")
        else:
            head = "".join(f"<th>{c}</th>" for c in value)
            rows = "".join("<tr>" + "".join(
                f"<td>{_rich_button(c) if isinstance(c, Button) else c}</td>" for c in row) + "</tr>"
                for row in block[2])
            out.append(f"<table bordered><tr>{head}</tr>{rows}</table>")
    return "".join(out)


def render_classic(page: Page) -> tuple[str, InlineKeyboardMarkup]:
    lines: list[str] = []
    keyboard: list[list] = []

    def key(b: Button, label: str | None = None):
        return btn(label or b.label, style=b.style, callback_data=b.data)

    for i, block in enumerate(page.blocks):
        kind, value = block[0], block[1]
        if kind == "title":
            lines += [f"<b><u>{value}</u></b>", ""]
        elif kind == "head":
            # a heading above buttons becomes a non-clickable header row
            if i + 1 < len(page.blocks) and page.blocks[i + 1][0] == "buttons":
                keyboard.append([btn(value, callback_data="noop")])
            else:
                lines.append(f"<b>{value}</b>")
        elif kind == "p":
            lines += [value, ""]
        elif kind == "quote":
            lines += [f"<blockquote>{value}</blockquote>", ""]
        elif kind == "list":
            lines += [f"• {item}" for item in value] + [""]
        elif kind == "buttons":
            keyboard.append([key(b) for b in value])
        else:
            for row in block[2]:
                for cell in row[1:]:
                    if isinstance(cell, Button):
                        name = row[0]
                        value_text = next((c for c in row[1:] if isinstance(c, str) and c), cell.label)
                        keyboard.append([key(cell, f"{name} : {value_text}")])
                        break
    return "\n".join(lines).strip(), InlineKeyboardMarkup(keyboard)


def _rich_message(ctx, page: Page):
    if not ctx.flags.rich_messages:
        return None
    try:
        from pyrogram.types import InputRichMessage
    except ImportError:                    # Kurigram older than the rich-message releases
        return None
    return InputRichMessage(html=render_rich(page))


async def send_page(ctx, client, chat_id: int, page: Page):
    rich = _rich_message(ctx, page)
    if rich is not None:
        try:
            return await ctx.sender.call(chat_id, client.send_rich_message, chat_id, rich)
        except Exception as exc:  # not supported here: use the plain layout
            log.warning("rich message failed (%r); sending the plain layout", exc)
    text, markup = render_classic(page)
    return await ctx.sender.call(chat_id, client.send_message, chat_id, text, reply_markup=markup,
                                 parse_mode=_HTML, link_preview_options=_NO_PREVIEW)


async def edit_page(ctx, message, page: Page) -> None:
    rich = _rich_message(ctx, page)
    if rich is not None:
        try:
            await ctx.sender.edit(message.chat.id, message.edit_text, rich_message=rich)
            return
        except Exception as exc:
            if "NotModified" in type(exc).__name__:
                return
            log.warning("rich edit failed (%r); using the plain layout", exc)
    text, markup = render_classic(page)
    try:
        await ctx.sender.edit(message.chat.id, message.edit_text, text, reply_markup=markup,
                              parse_mode=_HTML, link_preview_options=_NO_PREVIEW)
    except Exception as exc:  # e.g. message not modified
        log.debug("menu edit skipped: %r", exc)
