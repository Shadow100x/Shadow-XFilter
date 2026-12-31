"""Pure formatting helpers (sizes, labels, deep links, captions)."""
from __future__ import annotations

import html
import math
import re

from bot.Script import script
from bot.services.chat.fonts import styled


def human_size(num: int | float) -> str:
    size = float(num or 0)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} GB"


def fmt_duration(seconds: int) -> str:
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds} sec"
    minutes, sec = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes} min" + (f" {sec} sec" if sec else "")
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h" + (f" {minutes} min" if minutes else "")


def truncate(text: str, limit: int) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: max(limit - 1, 1)].rstrip() + "…"


def start_link(bot_username: str, kind: str, ident: str) -> str:
    """Deep link that opens the bot with payload "<kind>_<ident>" (f=file, s=search)."""
    return f"https://t.me/{bot_username.lstrip('@')}?start={kind}_{ident}"


def deep_link(bot_username: str, unique_id: str) -> str:
    return start_link(bot_username, "f", unique_id)


def page_count(total: int, per_page: int) -> int:
    return max(1, math.ceil(total / per_page))


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return ""


def render_caption(template: str, doc: dict, html_extra: dict[str, str] | None = None,
                   font: str = "smallcaps", **extra: str) -> str:
    """Fill the caption template with HTML-escaped file fields."""
    values = _SafeDict(
        file_name=html.escape(styled(display_name(doc.get("file_name") or ""), font)),
        file_size=human_size(doc.get("file_size", 0)),
        file_caption=html.escape(doc.get("caption") or ""),
        title=html.escape(doc.get("title") or ""),
        year=doc.get("year") or "",
        quality=(doc.get("quality") or "").upper(),
        languages=", ".join(x.title() for x in doc.get("languages") or []),
        **{k: html.escape(v) for k, v in extra.items()},
        **(html_extra or {}),
    )
    try:
        return template.format_map(values)
    except (ValueError, IndexError, KeyError):
        return f"<b>{values['file_name']}</b>\n\n💾 {values['file_size']}"


def display_name(file_name: str, limit: int = 0) -> str:
    """A file name as people read it: no dots or underscores, optionally shortened.

    The middle is cut, so the title and the trailing quality/language stay visible.
    """
    name = re.sub(r"(?<!\d)\.|\.(?!\d)|[_+\[\]{}()•·∙●]+", " ", file_name or "")
    name = " ".join(name.split())
    if limit and len(name) > limit:
        head = limit * 2 // 3
        name = name[:head].rstrip() + "…" + name[-(limit - head - 1):].lstrip()
    return name


# ------------------------------------------------------------------ result cards


_SEP = r"[ \-]?"
_TAGS = (("HDCam", "hdcam"), ("HDTC", "hdtc"), ("CamRip", f"cam{_SEP}rip"), ("TS", "ts|hdts"),
         ("TC", "tc"), ("TeleSync", "telesync"), ("DVDScr", f"dvd{_SEP}scr"),
         ("DVDRip", f"dvd{_SEP}rip"), ("PreDVD", f"pre{_SEP}dvd"), ("WEBRip", f"web{_SEP}rip"),
         ("WEB-DL", f"web{_SEP}dl"), ("TVRip", f"tv{_SEP}rip"), ("HDTV", "hdtv"),
         ("BluRay", f"blu{_SEP}ray"), ("BRRip", f"br{_SEP}rip"), ("BDRip", f"bd{_SEP}rip"),
         ("HDRip", f"hd{_SEP}rip"), ("HEVC", "x265|hevc|h ?265"), ("x264", "x264|h ?264|avc"))
_TAG_PATTERNS = tuple((label, re.compile(rf"\b(?:{pat})\b")) for label, pat in _TAGS)
_VIDEO_EXT = re.compile(r"\.(?:mkv|mp4|avi|mov|wmv|flv|webm|m4v|mpg|mpeg|ts)$")


def file_tags(name: str) -> tuple[str, ...]:
    """Every file type read from a file name, e.g. ("WEB-DL", "HEVC")."""
    low = re.sub(r"[._+]+", " ", _VIDEO_EXT.sub("", (name or "").lower()))
    return tuple(label for label, pat in _TAG_PATTERNS if pat.search(low))


def fmt_runtime(minutes) -> str:
    try:
        minutes = int(minutes)
    except (TypeError, ValueError):
        return ""
    if minutes <= 0:
        return ""
    h, m = divmod(minutes, 60)
    return (f"{h}h " if h else "") + (f"{m}m" if m else "").strip()


def file_line(number: int, f: dict, font: str, link: str = "", limit: int = 0) -> str:
    """One result: "1. [1.18 GB] File name", linked to the file when `link` is given."""
    text = f"[{human_size(f.get('file_size', 0))}] {display_name(f.get('file_name', ''), limit)}"
    text = html.escape(styled(text, font))
    if link:
        text = f'<a href="{link}{f["_id"]}">{text}</a>'
    return f"<b>{number}. {text}</b>"


def mention(user_id: int, name: str | None) -> str:
    return f'<a href="tg://user?id={user_id}">{html.escape(name or "there")}</a>'


def greeting(hour: int) -> str:
    if hour < 12:
        return script.GOOD_MORNING
    if hour < 17:
        return script.GOOD_AFTERNOON
    return script.GOOD_EVENING if hour < 21 else script.GOOD_NIGHT


_TAG = re.compile(r"<[^>]+>")


def visible_len(text: str) -> int:
    """Length as Telegram counts it: tags removed, emoji counted as two."""
    return len(html.unescape(_TAG.sub("", text)).encode("utf-16-le")) // 2


def results_caption(heading: str, facts: list[str], files: list[dict], limit: int = 1000,
                    footer: list[str] | None = None, active: str = "", link: str = "",
                    show_rows: bool = True, font: str = "smallcaps", start: int = 1) -> str:
    """Title card and numbered files, kept within Telegram's caption limit."""
    def build(name_limit: int, rows: list[dict]) -> str:
        parts = [script.CARD_TITLE.format(title=html.escape(heading))]
        for block in (facts, footer or []):
            lines = [line for line in block if line]
            if lines:
                parts.append("\n".join(lines))
        if active:
            parts.append(f"🔎 {html.escape(active)}")
        parts.append(script.CARD_FILES_HERE)
        if show_rows:
            parts += [file_line(n, f, font, link, name_limit) for n, f in enumerate(rows, start)]
        return "\n\n".join(parts)

    def size(text: str) -> int:
        return len(html.unescape(_TAG.sub("", text)))

    for name_limit in (0, 70, 56, 44, 34):
        text = build(name_limit, files)
        if size(text) <= limit:
            return text
    rows = list(files)
    while rows and size(build(34, rows)) > limit:
        rows.pop()                      # drop whole rows, never cut an HTML tag in half
    return build(34, rows)
