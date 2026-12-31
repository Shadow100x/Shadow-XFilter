"""Titles for the "did you mean" buttons, looked up online (IMDb first, then TMDB)."""
from __future__ import annotations

import asyncio
import logging
import re

log = logging.getLogger(__name__)
_KINDS = {"movie", "tv series", "tvseries", "tvminiseries", "tvmovie"}
_YEAR = re.compile(r"\b(?:19|20)\d{2}\b")

try:
    from imdbkit import IMDBKit
    _imdb = IMDBKit()
except Exception:  # not installed or it failed to start: TMDB is used instead
    _imdb = None


def _search(query: str, limit: int) -> list[str]:
    years = _YEAR.findall(query)
    title = _YEAR.sub(" ", query).strip() or query
    found = _imdb.search_movie(title.lower())
    movies = list(getattr(found, "titles", None) or [])[:limit * 2]
    if years:
        movies = [m for m in movies if str(m.year) == years[-1]] or movies
    movies = [m for m in movies if (m.kind or "").lower() in _KINDS] or movies
    return list(dict.fromkeys(m.title for m in movies if m.title))[:limit]


async def suggestions(query: str, tmdb, limit: int = 8) -> list[str]:
    if _imdb is not None:
        try:
            titles = await asyncio.wait_for(asyncio.to_thread(_search, query, limit), 8)
            if titles:
                return titles
        except Exception as exc:
            log.warning("IMDb search failed: %r", exc)
    return await tmdb.suggest(query, limit) if tmdb.enabled else []
