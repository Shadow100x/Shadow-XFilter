"""Turn a user's message into search tokens that match indexed tokens."""
from __future__ import annotations

import re

from bot.services.search.parser import ALIAS_TO_LANG, LANGUAGES
from bot.services.search.text import tokenize

NOISE = frozenset({
    "pls", "plz", "please", "send", "give", "gib", "me", "movie", "movies", "film",
    "full", "hd", "dub", "dubbed", "download", "link", "latest", "new", "file", "files", "series",
})
_SEASON_TOKEN = re.compile(r"^s(\d{1,2})$")
_SE_TOKEN = re.compile(r"^s(\d{1,2})e(\d{1,3})$")
# words that describe a release rather than name it
_ATTRIBUTE = re.compile(r"^(?:(?:19|20)\d{2}|\d{3,4}p|4k|s\d{2}(?:e\d{2,3})?|e\d{2,3}|dubbed|dual|audio)$")


def parse_query(raw: str) -> list[str]:
    tokens = tokenize(raw)
    merged: list[str] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
        if tok in ("season", "seasons") and nxt.isdigit():
            merged.append(f"s{int(nxt):02d}")
            i += 2
        elif tok in ("episode", "episodes", "ep") and nxt.isdigit():
            merged.append(f"e{int(nxt):02d}")
            i += 2
        else:
            merged.append(tok)
            i += 1

    out: dict[str, None] = {}
    for tok in merged:
        if tok in NOISE:
            continue
        if (m := _SE_TOKEN.match(tok)):
            tok = f"s{int(m.group(1)):02d}e{int(m.group(2)):02d}"
        elif (m := _SEASON_TOKEN.match(tok)):
            tok = f"s{int(m.group(1)):02d}"
        out.setdefault(tok, None)
    result = list(out)

    if len(result) > 1:  # short codes like "tam" only as extra words, never alone
        result = [ALIAS_TO_LANG.get(t, t) for t in result]
        result = list(dict.fromkeys(result))
        result = [t for t in result if not (len(t) == 1 and t.isalpha())] or result
    return result


def apply_alias(tokens: list[str], aliases: dict[str, list[str]]) -> list[str]:
    """Replace the longest admin-defined alias found at the start of the query."""
    for n in range(len(tokens), 0, -1):
        target = aliases.get(" ".join(tokens[:n]))
        if target:
            return list(dict.fromkeys(target + tokens[n:]))
    return tokens


def title_words(tokens: list[str]) -> list[str]:
    """The query without year, quality, language and season/episode words."""
    words = [t for t in tokens if not _ATTRIBUTE.match(t) and t not in LANGUAGES]
    return words or tokens


def exact_titles(tokens: list[str]) -> list[str]:
    """Normalised titles that would be an exact match for this query."""
    return list(dict.fromkeys((" ".join(title_words(tokens)), " ".join(tokens))))
