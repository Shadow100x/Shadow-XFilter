"""Builds update-channel posts and batches new files per title ."""
from __future__ import annotations

import difflib
import html
import time
from dataclasses import dataclass, field
from typing import Callable

from bot.Script import script
from bot.services.chat.format import file_tags, visible_len
from bot.services.search.text import normalize

_PLATFORMS = {"nf": "Netflix", "netflix": "Netflix", "amzn": "Prime Video", "sonyliv": "SonyLiv",
              "sliv": "SonyLiv", "hotstar": "JioHotstar", "jhs": "JioHotstar", "zee5": "ZEE5",
              "aha": "Aha", "hbo": "HBO Max", "atvp": "Apple TV+", "hoichoi": "Hoichoi",
              "sunnxt": "Sun NXT"}

_QUALITY_ORDER = {"140p": -3, "240p": -2, "360p": 0, "480p": 1, "540p": 1.5, "576p": 2, "720p": 3, "1080p": 4,
                  "1440p": 5, "2160p": 6, "4k": 7}


@dataclass
class Batch:
    key: tuple
    source: int
    docs: list[dict] = field(default_factory=list)
    first_at: float = 0.0
    last_at: float = 0.0


class UpdateBatcher:
    """Groups files of the same title so one post is made per title, not per file."""

    def __init__(self, quiet: float = 4.0, max_wait: float = 15.0,
                 max_batches: int = 500, clock: Callable[[], float] = time.monotonic) -> None:
        self.quiet, self.max_wait, self.max_batches = quiet, max_wait, max_batches
        self._clock = clock
        self._batches: dict[tuple, Batch] = {}

    def _key_for(self, source: int, norm: str) -> tuple:
        """One batch per title: seasons, years and near-identical spellings share it."""
        exact = (source, norm)
        if exact in self._batches:
            return exact
        for src, other in self._batches:
            same_numbers = [w for w in other.split() if w.isdigit()] == \
                [w for w in norm.split() if w.isdigit()]       # "Panda 3" is not "Panda 4"
            if (src == source and same_numbers
                    and difflib.SequenceMatcher(None, other, norm).ratio() >= 0.88):
                return (src, other)
        return exact

    def add(self, source: int, doc: dict) -> None:
        now = self._clock()
        key = self._key_for(source, doc["title_norm"])
        batch = self._batches.get(key)
        if batch is None:
            if len(self._batches) >= self.max_batches:  # bound memory: flush the oldest
                oldest = min(self._batches.values(), key=lambda b: b.first_at)
                oldest.first_at = now - self.max_wait - 1
            batch = self._batches[key] = Batch(key, source, [], now, now)
        batch.docs.append(doc)
        batch.last_at = now

    def pop_ready(self) -> list[Batch]:
        now = self._clock()
        ready = [b for b in self._batches.values()
                 if now - b.last_at >= self.quiet or now - b.first_at >= self.max_wait]
        for b in ready:
            del self._batches[b.key]
        return ready


def summarize(docs: list[dict]) -> dict:
    first = docs[0]
    years = [d["year"] for d in docs if d.get("year")]
    languages: list[str] = []
    for d in docs:
        for lang in d.get("languages") or []:
            if lang not in languages:
                languages.append(lang)
    sources: list[str] = []
    for d in docs:
        for tag in file_tags(d.get("file_name", "")):
            if tag and tag not in sources:
                sources.append(tag)
    platforms: list[str] = []
    for d in docs:
        for word in normalize(d.get("file_name", "")).split():
            name = _PLATFORMS.get(word)
            if name and name not in platforms:
                platforms.append(name)
    return {
        "title": first["title"],
        "year": max(set(years), key=years.count) if years else None,
        "is_series": any(d.get("is_series") for d in docs),
        "qualities": sorted({d["quality"] for d in docs if d.get("quality")},
                            key=lambda q: _QUALITY_ORDER.get(q, 99)),
        "sources": sources,
        "platforms": platforms,
        "languages": languages,
        "seasons": sorted({d["season"] for d in docs if d.get("season") is not None}),
        "episodes": sorted({d["episode"] for d in docs if d.get("episode") is not None}),
    }


def merge_summary(old: dict, new: dict) -> dict:
    """What an existing post should say after more files of its title arrived."""
    out = {**old, "is_series": old["is_series"] or new["is_series"], "year": old["year"] or new["year"]}
    for key in ("qualities", "sources", "platforms", "languages", "seasons", "episodes"):
        out[key] = list(dict.fromkeys(list(old.get(key) or []) + list(new.get(key) or [])))
    out["qualities"].sort(key=lambda q: _QUALITY_ORDER.get(q, 99))
    out["seasons"].sort()
    out["episodes"].sort()
    return out


_NOT_AUDIO = {"dual", "multi", "audio", "dubbed", "dub", "hq"}


def _fmt_seasons(seasons: list[int]) -> str:
    if len(seasons) > 2 and seasons == list(range(seasons[0], seasons[-1] + 1)):
        return f"{seasons[0]}–{seasons[-1]}"
    return ", ".join(map(str, seasons))


def _fmt_episodes(eps: list[int]) -> str:
    if len(eps) == 1:
        return str(eps[0])
    if eps == list(range(eps[0], eps[-1] + 1)):
        return f"{eps[0]}–{eps[-1]}"
    shown = ", ".join(map(str, eps[:6]))
    return shown + ("…" if len(eps) > 6 else "")


def fmt_available(overview: dict[int, tuple[int, bool]], totals: dict | None) -> str:
    """e.g. "S1 (10 eps)  S2 (7/10 eps)  S3 (Complete)" from what the index holds."""
    items = sorted(overview.items())
    prefix = ""
    if len(items) > 8:
        prefix = f"+{len(items) - 6} earlier  "
        items = items[-6:]
    parts = []
    for season, (eps, pack) in items:
        total = (totals or {}).get(str(season))
        if pack and not eps:
            label = "Complete"
        elif total and eps < total:
            label = f"{eps}/{total} eps"
        else:
            label = f"{eps} eps"
        parts.append(f"S{season} ({label})")
    return prefix + "  ".join(parts)


def build_post(summary: dict, meta: dict | None) -> str:
    meta = meta or {}
    title = html.escape(meta.get("title") or summary["title"])
    year = meta.get("year") or summary["year"]
    series = summary["is_series"]
    head = script.UPDATE_HEADER.format(tag="Web Series" if series else "Movie")
    rows = [script.UPDATE_TITLE.format(title=f"{title} {year}" if year else title), ""]
    genres = ", ".join((meta.get("genres") or [])[:4])
    ott = ", ".join((meta.get("providers") or summary["platforms"])[:3])
    quality = ", ".join(["4K" if q == "4k" else q for q in summary["qualities"]] + summary["sources"])
    audio = ", ".join(x.title() for x in summary["languages"] if x.lower() not in _NOT_AUDIO)
    rating = f"{meta['rating']}/10" if meta.get("rating") else ""
    for template, value in ((script.UPDATE_GENRES, genres), (script.UPDATE_OTT, ott),
                            (script.UPDATE_QUALITY, quality), (script.UPDATE_AUDIO, audio),
                            (script.UPDATE_RATING, rating)):
        rows.append(template.format(value=html.escape(value or "N/A")))
    if series and summary["seasons"]:
        label = "Season" if len(summary["seasons"]) == 1 else "Seasons"
        new = f"{label} {_fmt_seasons(summary['seasons'])}"
        if summary["episodes"] and len(summary["seasons"]) == 1:
            word = "Episode" if len(summary["episodes"]) == 1 else "Episodes"
            new += f"  {word} {_fmt_episodes(summary['episodes'])}"
        rows.append(script.UPDATE_NEW.format(value=new))
        if summary.get("overview"):
            rows.append(script.UPDATE_AVAILABLE.format(
                value=fmt_available(summary["overview"], meta.get("seasons"))))
    return f"{head}\n\n<blockquote>" + "\n".join(rows) + "</blockquote>"


def build_list(head: str, entries: list[dict], max_len: int = 3900) -> str:
    """Numbered hyperlinks, each with its languages in a quote.

    Entries are dicts with `title`, `url`, and optionally `year`, `languages` and `mark`.
    Whole entries are dropped from the end until the text fits (1024 for photo captions).
    """
    def render(items: list[dict]) -> str:
        lines = [head, ""]
        for n, e in enumerate(items, 1):
            title = f"{e['title']} {e['year']}" if e.get("year") else e["title"]
            lines.append(script.LIST_ENTRY.format(n=n, mark=e.get("mark", ""),
                                                  url=html.escape(e["url"]), title=html.escape(title)))
            langs = [x.title() for x in sorted(e.get("languages") or []) if x.lower() not in _NOT_AUDIO]
            lines.append(script.LIST_LANGS.format(langs="  ".join(langs) or "N/A"))
        return "\n".join(lines)

    count = len(entries)
    while count > 1 and visible_len(render(entries[:count])) > max_len:
        count -= 1
    return render(entries[:count])
