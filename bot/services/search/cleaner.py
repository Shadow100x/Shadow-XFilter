"""Strips site, channel and bot tags from file names and captions.

Layers (all automatic at index time):
1. a built-in seed list plus admin-approved words;
2. pattern rules: @handles, links, leading "Site - " prefixes, and, in the tag area
   only (after the title), tokens containing bot/channel/tg/telegram/movies/...;
3. frequency learning lives elsewhere: it only *proposes* words for approval.
The title itself is never modified.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

from bot.services.search.parser import ALIAS_TO_LANG, analyze, clean_name, split_ext

SEED_BAD_WORDS = frozenset({
    "privatemoviez", "toonworld4all", "themoviesboss", "1tamilmv", "tamilblasters",
    "1tamilblasters", "skymovieshd", "extraflix", "hdm2", "moviesmod", "hdhub4u",
    "mkvcinemas", "primefix", "join", "www", "villa", "tg", "original",
    "movies4u", "pyrobot", "movieshunt",
})
TAIL_SUBSTRINGS = ("bot", "channel", "tg", "telegram", "movies", "moviez", "cinemas", "filmy")
LEAD_SUBSTRINGS = ("movies", "moviez", "cinemas", "channel", "telegram", "filmy")
_TLDS = frozenset({"com", "net", "org", "xyz", "cc", "ws", "vip", "info", "club", "site",
                   "online", "link", "top", "in", "me", "to", "co"})

PROTECTED = frozenset({
    "web", "dl", "webdl", "webrip", "bluray", "brrip", "bdrip", "hdrip", "dvdrip", "hdtv",
    "pdtv", "tvrip", "hdcam", "camrip", "predvd", "hdts", "telesync", "dvdscr", "x264",
    "x265", "hevc", "avc", "aac", "ac3", "dd", "ddp", "dts", "atmos", "truehd", "flac",
    "opus", "mp3", "hdr", "hdr10", "hlg", "dv", "sdr", "dolby", "vision", "10bit", "8bit",
    "hq", "hd", "uhd", "fhd", "esub", "esubs", "msub", "msubs", "sub", "subs", "subbed",
    "engsub", "korsub", "dubbed", "dual", "audio", "multi", "org", "line", "proper",
    "repack", "extended", "uncut", "unrated", "remastered", "remux", "hybrid", "internal",
    "limited", "edition", "final", "cut", "directors", "complete", "combined", "collection",
    "pack", "season", "episode", "part", "vol", "full", "movie", "series", "show", "rip",
    "cam", "ts", "tc", "scr", "r5", "bd", "br", "nf", "amzn", "dsnp", "hmax", "atvp",
    "zee5", "sonyliv", "hotstar", "netflix", "prime", "disney", "jio", "aha", "sun", "nxt",
    "voot", "hulu", "hbo", "max", "imax", "hc",
}) | frozenset(ALIAS_TO_LANG)

_KEEP = re.compile(r"\d+(?:gb|mb)?|\d{3,4}p|[hx]26[45]|s\d{1,2}(?:e\d{1,3})?|e\d{1,3}|ep\d+|\d+bit|\d+k")
_URL = re.compile(r"(?:https?://|t\.me/)\S+", re.I)
_HANDLE = re.compile(r"@\w+")
_SITE = re.compile(r"\bwww\.[\w\-]+(?:\.[\w\-]+)+", re.I)
_LEAD_TAG = re.compile(r"^\s*[\[{][^\]}]*[\]}]")
_LEAD_SEG = re.compile(r"^(?P<seg>[^\-|–—]{2,40}?)\s+[\-|–—]\s+(?P<rest>\S.*)$")
_CHUNKS = re.compile(r"[^\s\[\](){}|]+|[\s\[\](){}|]+")
_EMPTY_BRACKETS = re.compile(r"[\[({]\s*[\])}]")
_PROMO = re.compile(r"\b(join|visit|follow|subscribe|download(?:ed)?|uploaded|powered|shared|"
                    r"credits?|support|request|backup|updates?)\b", re.I)
_HINT = re.compile(r"@\w+|t\.me/|https?://|www\.|\bchannel\b|\btelegram\b|\bgroup\b|"
                   r"\.(?:com|net|org|xyz|in|cc|me)\b", re.I)


@dataclass
class CleanResult:
    text: str
    removed: list[str] = field(default_factory=list)


def _core(part: str) -> str:
    return re.sub(r"[^0-9a-z]", "", part.lower())


class Cleaner:
    def __init__(self, extra: Iterable[str] = (), keep: Iterable[str] = ()) -> None:
        self.bad: set[str] = {_core(w) for w in SEED_BAD_WORDS | set(extra) if _core(w)}
        self.keep: set[str] = {_core(w) for w in keep}

    def add(self, word: str) -> None:
        self.bad.add(_core(word))
        self.keep.discard(_core(word))

    def remove(self, word: str) -> None:
        self.bad.discard(_core(word))

    def protect(self, word: str) -> None:
        self.keep.add(_core(word))

    # ------------------------------------------------------------------ rules
    def _is_bad(self, part: str, *, substrings: bool = True) -> bool:
        low = _core(part)
        if not low:
            return False
        if low in self.bad:
            return True
        if low in PROTECTED or low in self.keep or _KEEP.fullmatch(low):
            return False
        return substrings and len(low) >= 3 and any(s in low for s in TAIL_SUBSTRINGS)

    def _clean_tokens(self, text: str, removed: list[str], *, substrings: bool) -> str:
        out: list[str] = []
        prev_removed = False
        for chunk in _CHUNKS.findall(text):
            if chunk[0] in " \t[](){}|" or chunk.isspace():
                out.append(chunk)
                continue
            if prev_removed and _core(chunk) in _TLDS:
                removed.append(chunk)
                continue
            parts = chunk.split("-")
            kept = [p for p in parts if not (p and self._is_bad(p, substrings=substrings))]
            dropped = [p for p in parts if p and p not in kept]
            if dropped:
                removed.extend(dropped)
                prev_removed = True
                joined = "-".join(p for p in kept if p)
                if joined:
                    out.append(joined)
                continue
            prev_removed = False
            out.append(chunk)
        return "".join(out)

    @staticmethod
    def _tidy(text: str) -> str:
        text = _EMPTY_BRACKETS.sub(" ", text)
        text = re.sub(r"\s*[\-|–—]\s*(?=[\-|–—]|$)", " ", text)
        return re.sub(r"\s+", " ", text).strip(" -–—|")

    def _drop_lead_segment(self, text: str, removed: list[str]) -> str:
        m = _LEAD_SEG.match(text)
        if not m:
            return text
        seg = m.group("seg").strip()
        words = seg.split()
        site_like = len(words) == 1 and len(_core(seg)) >= 6 and any(
            s in _core(seg) for s in LEAD_SUBSTRINGS)
        if _core(seg) in self.bad or site_like:
            removed.append(seg)
            return m.group("rest")
        return text

    # -------------------------------------------------------------- filenames
    def clean_filename(self, file_name: str) -> CleanResult:
        """Return the cleaned name, or the original untouched if nothing was removed."""
        original = (file_name or "").strip()
        stem, ext = split_ext(original)
        removed = [m.group() for m in _HANDLE.finditer(stem)]
        removed += [m.group() for m in _SITE.finditer(stem)]
        lead = _LEAD_TAG.match(stem)
        if lead:
            removed.append(lead.group().strip())
        stem = _URL.sub(lambda m: (removed.append(m.group()) or " "), stem)

        text = clean_name(stem)
        text = self._drop_lead_segment(text, removed)
        _, cut = analyze(text)
        head, tail = text[:cut], text[cut:]
        opener = re.search(r"[\[({]\s*$", head)
        if opener:  # the year sat inside brackets: keep the bracket with it
            tail = head[opener.start():].strip() + tail
            head = head[:opener.start()]
        if tail:
            tail = self._clean_tokens(tail, removed, substrings=True)
        if not removed:
            return CleanResult(original, [])
        rebuilt = self._tidy(f"{head} {tail}")
        return CleanResult((rebuilt + ext) if rebuilt else original, removed)

    def candidates(self, file_name: str, limit: int = 6) -> list[str]:
        """Unknown tag-area words worth counting for the learning/approval flow."""
        stem, _ = split_ext(file_name or "")
        text = clean_name(stem)
        parsed, cut = analyze(text)
        head_words = {_core(w) for w in text[:cut].split()}
        found: dict[str, None] = {}
        for chunk in _CHUNKS.findall(text[cut:]):
            for part in chunk.split("-"):
                low = _core(part)
                if (3 <= len(low) <= 25 and low.isalnum() and not low.isdigit()
                        and low not in head_words and low not in self.bad
                        and low not in self.keep and low not in PROTECTED
                        and not _KEEP.fullmatch(low)):
                    found.setdefault(low, None)
        return list(found)[:limit]

    # --------------------------------------------------------------- captions
    def clean_caption(self, caption: str | None) -> CleanResult:
        original = (caption or "").strip()
        if not original:
            return CleanResult("", [])
        removed: list[str] = []
        lines_out: list[str] = []
        for i, line in enumerate(original.splitlines()):
            if i > 0 and _PROMO.search(line) and _HINT.search(line):
                removed.append(line.strip())
                continue
            before = len(removed)
            work = _URL.sub(lambda m: (removed.append(m.group()) or " "), line)
            work = _HANDLE.sub(lambda m: (removed.append(m.group()) or " "), work)
            work = self._clean_tokens(work, removed, substrings=i > 0)
            if i > 0 and len(removed) > before and _PROMO.search(line):
                continue  # "Uploaded by <junk>" leaves nothing worth keeping
            work = self._tidy(work)
            if len(re.sub(r"\W", "", work)) >= 2:
                lines_out.append(work)
        cleaned = "\n".join(lines_out)
        return CleanResult(cleaned if removed else original, removed)
