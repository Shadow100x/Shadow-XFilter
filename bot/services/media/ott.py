"""Streaming-platform names for update posts: one clean brand each, known platforms only."""
from __future__ import annotations

import re

# canonical name -> spellings TMDB uses (after lower-casing and dropping "with ads")
_BRANDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Netflix", ("netflix", "netflix standard with ads")),
    ("Prime Video", ("amazon prime video", "prime video", "amazon video")),
    ("JioHotstar", ("jiohotstar", "hotstar", "disney plus hotstar", "disney+ hotstar")),
    ("Disney+", ("disney plus", "disney+")),
    ("ZEE5", ("zee5",)),
    ("SonyLIV", ("sony liv", "sonyliv")),
    ("JioCinema", ("jiocinema", "jio cinema")),
    ("Apple TV+", ("apple tv plus", "apple tv+", "apple tv")),
    ("aha", ("aha",)),
    ("Sun NXT", ("sun nxt", "sunnxt")),
    ("ManoramaMAX", ("manoramamax", "manorama max")),
    ("Hoichoi", ("hoichoi",)),
    ("MX Player", ("mx player",)),
    ("Lionsgate Play", ("lionsgate play", "lionsgate+")),
    ("Max", ("max", "hbo max")),
    ("Hulu", ("hulu",)),
    ("Paramount+", ("paramount plus", "paramount+")),
    ("Peacock", ("peacock", "peacock premium")),
    ("MUBI", ("mubi",)),
    ("Crunchyroll", ("crunchyroll",)),
    ("YouTube", ("youtube",)),
)
_LOOKUP = {alias: brand for brand, aliases in _BRANDS for alias in aliases}
_NOISE = re.compile(r"\s*\b(with ads|standard with ads)\b", re.I)


def clean_providers(names: list[str], limit: int = 3) -> list[str]:
    """Merge spelling/plan variants, drop add-on channels, bundles and unknown platforms."""
    out: list[str] = []
    for raw in names or []:
        low = _NOISE.sub("", (raw or "").lower()).strip()
        if "channel" in low:                 # "Amazon Prime Video Channel", "... Apple TV Channel"
            continue
        brand = _LOOKUP.get(low)
        if brand and brand not in out:
            out.append(brand)
        if len(out) == limit:
            break
    return out
