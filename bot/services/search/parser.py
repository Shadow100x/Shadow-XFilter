"""Filename parser: title, year, season/episode, quality, language, rip type."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

# canonical name -> accepted spellings (short codes only count after the title)
LANGUAGES: dict[str, tuple[str, ...]] = {
    "malayalam": ("malayalam", "mal"),
    "tamil": ("tamil", "tam"),
    "english": ("english", "eng"),
    "hindi": ("hindi", "hin"),
    "telugu": ("telugu", "tel"),
    "kannada": ("kannada", "kan"),
    "gujarati": ("gujarati", "guj"),
    "marathi": ("marathi", "mar"),
    "punjabi": ("punjabi", "pun"),
    "bengali": ("bengali",),
    "korean": ("korean", "kor"),
    "japanese": ("japanese", "jpn"),
    "urdu": ("urdu",),
}
ALIAS_TO_LANG = {a: c for c, aliases in LANGUAGES.items() for a in aliases}
_FILLER = {"dual", "audio", "multi", "dubbed", "dub", "hq", "hdq", "clean"}

_EXT = re.compile(
    r"\.(mkv|mp4|avi|mov|wmv|flv|webm|m4v|mpg|mpeg|ts|zip|rar|7z|srt|ass|mp3|flac|m4a)$",
    re.I)
_HANDLE = re.compile(r"@\w+")
_SITE = re.compile(r"\bwww\.[\w\-]+(?:\.[\w\-]+)+", re.I)
_LEAD_TAG = re.compile(r"^\s*(?:\[[^\]]*\]|\{[^}]*\})[\s._\-–—]*")

# the year may be glued to the next word ("2024Tamil"), but never to more digits
_YEAR = re.compile(r"\b((?:19|20)\d{2})(?!\d)")
_SE = re.compile(r"\bS(\d{1,2})[ \-]?E(\d{1,3})\b", re.I)
_X = re.compile(r"\b(\d{1,2})x(\d{2,3})\b", re.I)
_SEASON_WORD = re.compile(r"\bSeasons?[ \-]?(\d{1,2})\b", re.I)
_SEASON_ONLY = re.compile(r"\bS(\d{1,2})\b", re.I)
_EP_WORD = re.compile(r"\bEp(?:isode)?[ \-]?(\d{1,3})\b", re.I)
_QUALITY = re.compile(r"\b(2160p|1440p|1080p|720p|576p|540p|480p|360p|240p|140p|4k|uhd)\b", re.I)
_SOURCE = re.compile(
    r"\b(web[ \-]?dl|webrip|blu[ \-]?ray|brrip|bdrip|hdrip|dvdrip|hdtv|hdcam|camrip|"
    r"predvd|pre[ \-]dvd|hdts|telesync|dvdscr|x264|x265|hevc|h[ ]?26[45]|10bit|amzn|"
    r"ddp\d|dd5|aac\d?|ac3|atmos|dts)\b", re.I)
_TRIM = " -–—|:([{.,"


@dataclass(frozen=True)
class ParsedName:
    title: str
    year: int | None
    season: int | None
    episode: int | None
    quality: str | None
    languages: tuple[str, ...]
    is_series: bool


def clean_name(file_name: str) -> str:
    """Drop extension, site tags, @handles and separators."""
    name = _EXT.sub("", (file_name or "").strip())
    name = _SITE.sub(" ", _HANDLE.sub(" ", name))
    while True:
        stripped = _LEAD_TAG.sub("", name)
        if stripped == name:
            break
        name = stripped
    name = re.sub(r"[._+•·∙●]+", " ", name)
    return re.sub(r"\s+", " ", name).strip(" -–—|:")


def _cuttable(text: str, pos: int) -> bool:
    return pos > 0 and text[:pos].strip(_TRIM) != ""


def split_ext(file_name: str) -> tuple[str, str]:
    """Split "Name.mkv" into ("Name", ".mkv"); unknown extensions stay in the stem."""
    m = _EXT.search((file_name or "").strip())
    if not m:
        return (file_name or "").strip(), ""
    name = (file_name or "").strip()
    return name[:m.start()], name[m.start():]


def parse_name(file_name: str, now_year: int | None = None) -> ParsedName:
    return analyze(clean_name(file_name), now_year)[0]


def analyze(text: str, now_year: int | None = None) -> tuple[ParsedName, int]:
    """Parse an already-cleaned name; also return where the title ends."""
    max_year = (now_year or datetime.now().year) + 1

    starts = [
        m.start()
        for pat in (_SE, _X, _SEASON_WORD, _SEASON_ONLY, _EP_WORD, _QUALITY, _SOURCE)
        for m in pat.finditer(text)
        if _cuttable(text, m.start())
    ]
    first_other = min(starts) if starts else len(text)

    years = [m for m in _YEAR.finditer(text)
             if 1900 <= int(m.group(1)) <= max_year and _cuttable(text, m.start())]
    before = [m for m in years if m.start() < first_other]
    chosen = before[-1] if before else (years[0] if years else None)
    year = int(chosen.group(1)) if chosen else None
    cut = min(first_other, chosen.start()) if chosen else first_other

    title = text[:cut].strip(_TRIM)
    tail = text[cut:]

    # languages written right after the title belong to the tags, not the title
    langs: list[str] = []
    words = title.split()
    while len(words) > 1:
        word = re.sub(r"\W", "", words[-1]).lower()
        if word in LANGUAGES:
            langs.append(word)
        elif word and word not in _FILLER:
            break
        words.pop()
    title = " ".join(words).strip(_TRIM) or text

    tail_tokens = re.findall(r"[a-z]+|\d+", tail.lower())   # "2024tamil" -> "2024", "tamil"
    for tok in tail_tokens:
        lang = ALIAS_TO_LANG.get(tok)
        if lang and lang not in langs:
            langs.append(lang)

    quality = None
    if (m := _QUALITY.search(text)):
        quality = m.group(1).lower()
        quality = "4k" if quality == "uhd" else quality

    season = episode = None
    if (m := _SE.search(text)) or (m := _X.search(text)):
        season, episode = int(m.group(1)), int(m.group(2))
    else:
        if (m := _SEASON_WORD.search(text)) or (m := _SEASON_ONLY.search(text)):
            season = int(m.group(1))
        if (m := _EP_WORD.search(text)):
            episode = int(m.group(1))

    return ParsedName(
        title=title, year=year, season=season, episode=episode, quality=quality,
        languages=tuple(langs),
        is_series=season is not None or episode is not None,
    ), cut
