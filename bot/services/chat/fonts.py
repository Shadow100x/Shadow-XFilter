"""Text styles for file names in search results and file captions."""
from __future__ import annotations

_LOWER = "abcdefghijklmnopqrstuvwxyz"
_UPPER = _LOWER.upper()
_DIGITS = "0123456789"


def _math(upper: int, lower: int, digits: int | None = None) -> dict:
    """Translation table for one of the Unicode "mathematical" alphabets."""
    table = {c: chr(upper + i) for i, c in enumerate(_UPPER)}
    table.update({c: chr(lower + i) for i, c in enumerate(_LOWER)})
    if digits:
        table.update({c: chr(digits + i) for i, c in enumerate(_DIGITS)})
    return str.maketrans(table)


_TABLES = {
    "smallcaps": str.maketrans(_LOWER, "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ"),
    "classic": {},                       # plain bold letters
    "sans": _math(0x1D5D4, 0x1D5EE, 0x1D7EC),
    "serif": _math(0x1D400, 0x1D41A, 0x1D7CE),
    "italic": _math(0x1D63C, 0x1D656, 0x1D7EC),
    "script": _math(0x1D4D0, 0x1D4EA),
    "mono": _math(0x1D670, 0x1D68A, 0x1D7F6),
}
FONTS = tuple(_TABLES)


def styled(text: str, font: str) -> str:
    """`text` in the chosen style. Pass plain text and HTML-escape the result."""
    return text.translate(_TABLES.get(font, _TABLES["smallcaps"]))


def label(font: str) -> str:
    """The style's name written in itself, for the settings buttons."""
    return styled(font.title(), font)
