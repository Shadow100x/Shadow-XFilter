"""Minimal TMDB client with a MongoDB cache. Never raises: failures mean "no data"."""
from __future__ import annotations

import difflib
import logging
from datetime import datetime, timedelta, timezone

import aiohttp

from bot.services.media.ott import clean_providers
from bot.services.search.text import normalize

log = logging.getLogger(__name__)
_BASE = "https://api.themoviedb.org/3"
_IMG = "https://image.tmdb.org/t/p"
_HIT_DAYS, _MISS_DAYS = 30, 2


class Tmdb:
    def __init__(self, api_key: str, language: str, region: str, cache_col=None) -> None:
        self.api_key = api_key
        self.language = language
        self.region = region
        self.cache = cache_col
        self._session: aiohttp.ClientSession | None = None

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def close(self) -> None:
        if self._session:
            await self._session.close()

    async def _get(self, path: str, **params) -> dict | None:
        if not self.enabled:
            return None
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))
        headers = {}
        params["language"] = self.language
        if self.api_key.startswith("eyJ"):          # v4 read-access token
            headers["Authorization"] = f"Bearer {self.api_key}"
        else:
            params["api_key"] = self.api_key
        try:
            async with self._session.get(f"{_BASE}{path}", params=params, headers=headers) as r:
                if r.status != 200:
                    log.warning("TMDB %s -> HTTP %s", path, r.status)
                    return None
                return await r.json()
        except Exception as exc:  # network trouble must not break posting
            log.warning("TMDB request failed: %r", exc)
            return None

    async def _cached(self, key: str):
        if self.cache is None:
            return None, False
        row = await self.cache.find_one({"_id": key})
        return (row["data"], True) if row else (None, False)

    async def _store(self, key: str, data, days: float) -> None:
        if self.cache is not None:
            await self.cache.update_one(
                {"_id": key},
                {"$set": {"data": data, "expires_at": datetime.now(timezone.utc) + timedelta(days=days)}},
                upsert=True)

    # ---------------------------------------------------------------- releases
    async def genres(self, kind: str) -> dict[str, int]:
        """Genre name -> id for "movie" or "tv" (cached for a month)."""
        key = f"g|{kind}|{self.language}"
        cached, hit = await self._cached(key)
        if hit and cached:
            return cached
        data = await self._get(f"/genre/{kind}/list")
        if not data:
            return {}
        out = {g["name"]: g["id"] for g in data.get("genres", [])}
        await self._store(key, out, _HIT_DAYS)
        return out

    async def discover(self, kind: str, since: str, until: str, *, region: str = "",
                       language: str = "", genre: int = 0, page: int = 1) -> dict | None:
        """Recent releases, most popular first. Dates are YYYY-MM-DD. Cached for 6 hours."""
        key = f"r2|{kind}|{since}|{until}|{region}|{language}|{genre}|{page}|{self.language}"
        cached, hit = await self._cached(key)
        if hit and cached:
            return cached
        params = {"sort_by": "popularity.desc", "include_adult": "false", "page": page}
        if kind == "movie":
            params.update({"release_date.gte": since, "release_date.lte": until})
            if region:
                params["region"] = region
        else:
            params.update({"first_air_date.gte": since, "first_air_date.lte": until})
            if region:
                params["with_origin_country"] = region
        if language:
            params["with_original_language"] = language
        if genre:
            params["with_genres"] = genre
        data = await self._get(f"/discover/{kind}", **params)
        if data is None:
            return None
        out = {"total_pages": min(data.get("total_pages", 1), 500), "results": [
            {"id": r["id"], "title": r.get("title") or r.get("name") or "?",
             "original": r.get("original_title") or r.get("original_name") or "",
             "year": (r.get("release_date") or r.get("first_air_date") or "")[:4],
             "lang": r.get("original_language") or "",
             "rating": round(r["vote_average"], 1) if r.get("vote_average") else None}
            for r in data.get("results", [])]}
        await self._store(key, out, 0.25)
        return out

    # ------------------------------------------------------------------ search
    @staticmethod
    def _pick(results: list[dict], title: str, year: int | None, kind: str) -> dict | None:
        name_key, orig_key, date_key = (("title", "original_title", "release_date")
                                        if kind == "movie" else ("name", "original_name", "first_air_date"))
        want = normalize(title)
        best, best_ratio = None, 0.0
        for r in results[:8]:
            r_year = int(r[date_key][:4]) if r.get(date_key) else None
            if year and r_year and abs(r_year - year) > 1:
                continue
            names = {normalize(r.get(name_key) or ""), normalize(r.get(orig_key) or "")}
            if want in names:
                return r
            ratio = max(difflib.SequenceMatcher(None, want, n).ratio() for n in names)
            if ratio > best_ratio:
                best, best_ratio = r, ratio
        return best if best_ratio >= 0.9 else None   # better no poster than a wrong one

    async def suggest(self, query: str, limit: int = 8) -> list[str]:
        """Film and series names close to a misspelt query; drops trailing words until found."""
        words = query.split()
        tries = [query] + ([" ".join(words[:-1]), words[0]] if len(words) > 1 else [])
        for text in dict.fromkeys(tries):
            data = await self._get("/search/multi", query=text, include_adult="false")
            names = [r.get("title") or r.get("name") for r in (data or {}).get("results", [])
                     if r.get("media_type") in ("movie", "tv")]
            if names:
                return list(dict.fromkeys(n for n in names if n))[:limit]
        return []

    async def search_candidates(self, title: str, year: int | None = None) -> list[dict]:
        out = []
        for kind, ykey in (("movie", "year"), ("tv", "first_air_date_year")):
            params = {"query": title}
            if year:
                params[ykey] = year
            data = await self._get(f"/search/{kind}", **params)
            for r in (data or {}).get("results", [])[:4]:
                date = r.get("release_date") or r.get("first_air_date") or ""
                out.append({"id": r["id"], "kind": kind,
                            "title": r.get("title") or r.get("name") or "?",
                            "year": date[:4]})
        return out

    async def find(self, title: str, year: int | None, is_series: bool,
                   override: tuple[int, str] | None = None) -> dict | None:
        """Metadata for a title: genres, rating, OTT, poster/backdrop URLs."""
        if not self.enabled:
            return None
        if override:
            return await self.details(override[1], override[0])
        kind = "tv" if is_series else "movie"
        key = f"s|{kind}|{normalize(title)}|{year or ''}"
        cached, hit = await self._cached(key)
        if hit:
            return await self.details(kind, cached) if cached else None
        params = {"query": title}
        if year:
            params["year" if kind == "movie" else "first_air_date_year"] = year
        data = await self._get(f"/search/{kind}", **params)
        if data is None:
            return None                      # network error: do not cache a miss
        match = self._pick(data.get("results", []), title, year, kind)
        if match is None and year:           # file names often carry a wrong year
            data = await self._get(f"/search/{kind}", query=title)
            match = self._pick((data or {}).get("results", []), title, None, kind)
        await self._store(key, match["id"] if match else None, _HIT_DAYS if match else _MISS_DAYS)
        return await self.details(kind, match["id"]) if match else None

    async def card(self, kind: str, tmdb_id: int) -> dict | None:
        """Everything the /imdb card shows (cached for a week)."""
        key = f"c|{kind}|{tmdb_id}|{self.language}"
        cached, hit = await self._cached(key)
        if hit and cached:
            return cached
        data = await self._get(f"/{kind}/{tmdb_id}", append_to_response="credits,external_ids")
        if not data:
            return None
        date = data.get("release_date") or data.get("first_air_date") or ""
        credits = data.get("credits") or {}
        if kind == "movie":
            makers = [c["name"] for c in credits.get("crew", []) if c.get("job") == "Director"][:2]
            runtime = data.get("runtime")
            imdb_id = data.get("imdb_id")
        else:
            makers = [c["name"] for c in data.get("created_by", [])][:2]
            runtime = (data.get("episode_run_time") or [None])[0]
            imdb_id = (data.get("external_ids") or {}).get("imdb_id")
        info = {
            "id": tmdb_id, "kind": kind, "title": data.get("title") or data.get("name") or "?",
            "year": date[:4] if date[:4].isdigit() else "", "tagline": data.get("tagline") or "",
            "overview": data.get("overview") or "", "genres": [g["name"] for g in data.get("genres", [])],
            "runtime": runtime, "rating": round(data["vote_average"], 1) if data.get("vote_average") else None,
            "votes": data.get("vote_count") or 0, "imdb_id": imdb_id or "",
            "makers": makers, "maker_label": "Director" if kind == "movie" else "Creator",
            "cast": [c["name"] for c in credits.get("cast", [])[:5]],
            "languages": [x.get("english_name") for x in data.get("spoken_languages", [])][:3],
            "seasons": data.get("number_of_seasons"), "episodes": data.get("number_of_episodes"),
            "poster": f"{_IMG}/w780{data['poster_path']}" if data.get("poster_path") else None,
        }
        await self._store(key, info, 7)
        return info

    @staticmethod
    def _best_image(images: list[dict], languages: list, min_width: int) -> str | None:
        """First image (TMDB lists the best first) in the most preferred language available."""
        usable = [i for i in images if (i.get("width") or 0) >= min_width and i.get("file_path")]
        for lang in languages:
            for image in usable:
                if image.get("iso_639_1") == lang:
                    return image["file_path"]
        return usable[0]["file_path"] if usable else None

    async def details(self, kind: str, tmdb_id: int) -> dict | None:
        key = f"d3|{kind}|{tmdb_id}"
        cached, hit = await self._cached(key)
        if hit and cached:
            return cached
        data = await self._get(f"/{kind}/{tmdb_id}", append_to_response="watch/providers,images",
                               include_image_language="en,hi,ta,te,ml,kn,mr,bn,pa,gu,ko,ja,zh,es,fr,xx,null")
        if not data:
            return None
        date = data.get("release_date") or data.get("first_air_date") or ""
        region = ((data.get("watch/providers") or {}).get("results") or {}).get(self.region, {})
        images = data.get("images") or {}
        original = data.get("original_language") or ""
        order = list(dict.fromkeys(["en", original, "xx", None]))
        poster = (self._best_image(images.get("posters") or [], order, 500)
                  or data.get("poster_path"))
        backdrop = (self._best_image(images.get("backdrops") or [], order, 780)
                    or data.get("backdrop_path"))
        runtime = data.get("runtime") or (data.get("episode_run_time") or [None])[0]
        info = {
            "id": tmdb_id, "kind": kind,
            "title": data.get("title") or data.get("name"),
            "year": int(date[:4]) if date[:4].isdigit() else None,
            "genres": [g["name"] for g in data.get("genres", [])],
            "rating": round(data["vote_average"], 1) if data.get("vote_average") else None,
            "runtime": runtime,
            "providers": clean_providers([p["provider_name"] for p in region.get("flatrate", [])]),
            "seasons": {str(x["season_number"]): x["episode_count"]
                        for x in data.get("seasons", [])
                        if x.get("season_number") and x.get("episode_count")},
            "poster": f"{_IMG}/w780{poster}" if poster else None,
            "backdrop": f"{_IMG}/w1280{backdrop}" if backdrop else None,
        }
        await self._store(key, info, _HIT_DAYS)
        return info
