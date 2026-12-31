"""Turn Telegram media into index documents."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

from bot.services.search.cleaner import Cleaner
from bot.services.search.parser import LANGUAGES, ParsedName, clean_name, parse_name, split_ext
from bot.services.search.text import normalize, tokenize

MAX_TOKENS = 40
_TME_LINK = re.compile(r"(?:https?://)?t\.me/(c/)?([\w\-]+)/(\d+)", re.I)


@dataclass(frozen=True)
class MediaInfo:
    unique_id: str
    file_id: str
    file_name: str | None
    file_size: int
    mime_type: str | None
    kind: str          # video | audio | document
    caption: str | None
    chat_id: int
    message_id: int
    cover: str | None = None      # custom video thumbnail


def build_tokens(file_name: str, parsed: ParsedName, caption: str | None = None) -> list[str]:
    tokens = tokenize(clean_name(file_name))
    if caption:
        tokens += tokenize(caption[:200])
    tokens += list(parsed.languages)
    if parsed.year:
        tokens.append(str(parsed.year))
    if parsed.quality:
        tokens.append(parsed.quality)
    if parsed.season is not None:
        tokens.append(f"s{parsed.season:02d}")
        if parsed.episode is not None:
            tokens.append(f"e{parsed.episode:02d}")
            tokens.append(f"s{parsed.season:02d}e{parsed.episode:02d}")
    elif parsed.episode is not None:
        tokens.append(f"e{parsed.episode:02d}")
    return list(dict.fromkeys(tokens))[:MAX_TOKENS]


_CAPTION_LANGS = {w: w for w in LANGUAGES}
_CAPTION_LANGS.update({"hin": "hindi", "eng": "english", "tam": "tamil", "tel": "telugu",
                       "mal": "malayalam"})


def release_key(file_name: str) -> str:
    """Two files are the same upload only when this and their exact size both match.

    The whole name counts, so x265, 10bit, UHD, part numbers and the like keep files apart.
    """
    return normalize(file_name)


def build_doc(info: MediaInfo, now: datetime, include_caption: bool = True,
              cleaner: Cleaner | None = None, keep_caption: bool = False) -> dict | None:
    orig_name = (info.file_name or "").strip()
    orig_caption = (info.caption or "").strip()
    name, caption = orig_name, orig_caption
    if cleaner is not None:
        if orig_name:
            name = cleaner.clean_filename(orig_name).text
        caption = cleaner.clean_caption(orig_caption).text
    if not name and caption:
        name = caption.splitlines()[0][:200]
    if not name:
        return None
    parsed = parse_name(name)
    title_norm = normalize(parsed.title)
    if not title_norm and caption:          # the file name was only tags: try the caption
        name = caption.splitlines()[0][:200]
        parsed = parse_name(name)
        title_norm = normalize(parsed.title)
    if not title_norm:
        return None
    languages = list(parsed.languages)
    languages += [lang for word in tokenize(orig_caption[:400])
                  if (lang := _CAPTION_LANGS.get(word)) and lang not in languages]
    languages = list(dict.fromkeys(languages))
    doc = {
        "_id": info.unique_id,
        "file_id": info.file_id,
        "file_name": name,
        "file_size": int(info.file_size or 0),
        "mime_type": info.mime_type,
        "kind": info.kind,
        "title": parsed.title,
        "title_norm": title_norm,
        "year": parsed.year,
        "season": parsed.season,
        "episode": parsed.episode,
        "quality": parsed.quality,
        "languages": languages,
        "is_series": parsed.is_series,
        "tokens": list(dict.fromkeys(
            build_tokens(name, parsed, caption if include_caption else None) + languages)),
        "chat_id": info.chat_id,
        "message_id": info.message_id,
        "indexed_at": now,
    }
    if info.cover:
        doc["cover"] = info.cover
    if keep_caption and caption:
        doc["caption"] = caption[:1024]
    if name != orig_name and orig_name:
        doc["orig_name"] = orig_name
    return doc


DERIVED_FIELDS = ("file_name", "title", "title_norm", "year", "season", "episode",
                  "quality", "languages", "is_series", "tokens")
ORIG_FIELDS = ("orig_name",)
# written only when they carry information (saves space; queries treat "missing" like null/false)
OPTIONAL_FIELDS = ("year", "season", "episode", "quality", "languages")


def slim(doc: dict) -> dict:
    """The compact form that is written to MongoDB."""
    out = dict(doc)
    out.pop("kind", None)                          # never read back
    if split_ext(out.get("file_name") or "")[1]:   # the extension already tells the type
        out.pop("mime_type", None)
    for key in OPTIONAL_FIELDS:
        if key in out and out[key] in (None, False, []):
            del out[key]
    return out


def rebuild_doc(doc: dict, cleaner: Cleaner, include_caption: bool = True) -> dict | None:
    """Re-derive a stored document from its original name/caption (for /reclean)."""
    info = MediaInfo(
        unique_id=doc["_id"], file_id=doc["file_id"],
        file_name=doc.get("orig_name") or doc.get("file_name"),
        file_size=doc.get("file_size", 0), mime_type=doc.get("mime_type"),
        kind=doc.get("kind", "document"),
        caption=None,
        chat_id=doc.get("chat_id", 0), message_id=doc.get("message_id", 0))
    new = build_doc(info, doc["indexed_at"], include_caption, cleaner)
    if new is not None:                      # languages found in the caption are kept
        new["languages"] = list(dict.fromkeys(new["languages"] + list(doc.get("languages") or [])))
    return new


def parse_index_args(args: list[str]) -> tuple[int | str, int, int] | None:
    """Accept `<chat> <last>`, `<chat> <first> <last>` or a t.me message link."""
    if not args:
        return None
    link = _TME_LINK.search(args[0])
    if link and len(args) == 1:
        private, ref, last = link.groups()
        chat: int | str = int(f"-100{ref}") if private else f"@{ref}"
        return (chat, 1, int(last)) if int(last) >= 1 else None
    ref = args[0]
    try:
        chat = int(ref)
    except ValueError:
        chat = ref if ref.startswith("@") else None
        if chat is None:
            return None
    try:
        nums = [int(x) for x in args[1:3]]
    except ValueError:
        return None
    if len(nums) == 1:
        first, last = 1, nums[0]
    elif len(nums) == 2:
        first, last = nums
    else:
        return None
    if first < 1 or last < first:
        return None
    return chat, first, last
