"""Button helper: colours are used sparingly (Get Files, Close, Approve/Reject)."""
from __future__ import annotations

from pyrogram import enums
from pyrogram.types import InlineKeyboardButton

_enabled = True


def configure(enabled: bool) -> None:
    global _enabled
    _enabled = enabled


def btn(text: str, *, style: str | None = None, **kwargs) -> InlineKeyboardButton:
    """InlineKeyboardButton with an optional colour: "primary", "success" or "danger"."""
    styles = getattr(enums, "ButtonStyle", None)
    if style and _enabled and styles is not None:
        try:
            return InlineKeyboardButton(text, style=getattr(styles, style.upper()), **kwargs)
        except TypeError:  # older Kurigram without coloured buttons
            pass
    return InlineKeyboardButton(text, **kwargs)
