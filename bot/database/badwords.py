"""Admin-approved bad words and the statistics behind the approval prompts."""
from __future__ import annotations

from pymongo import UpdateOne

_MAX_TITLES = 40


class BadWordsRepo:
    def __init__(self, db) -> None:
        self.words = db.badwords
        self.stats = db.tag_stats
        self._settled: set[str] = set()   # tokens already approved/rejected/pending

    async def load(self) -> tuple[set[str], set[str]]:
        """Return (approved words, rejected words) and remember settled tokens."""
        approved = {r["_id"] for r in await self.words.find({}).to_list(length=None)}
        rows = await self.stats.find({"status": {"$exists": True}},
                                     {"status": 1}).to_list(length=None)
        self._settled = {r["_id"] for r in rows} | approved
        return approved, {r["_id"] for r in rows if r["status"] == "rejected"}

    async def approved(self) -> list[str]:
        return sorted(r["_id"] for r in await self.words.find({}).to_list(length=None))

    async def pending(self) -> list[dict]:
        return await self.stats.find({"status": "pending"}).to_list(length=None)

    async def clear_pending(self) -> int:
        """Forget the queue. A word can be suggested again if it keeps appearing."""
        words = [r["_id"] for r in await self.pending()]
        res = await self.stats.delete_many({"_id": {"$in": words}, "status": "pending"})
        self._settled.difference_update(words)
        return res.deleted_count

    async def add(self, word: str) -> None:
        await self.words.update_one({"_id": word}, {"$set": {"word": word}}, upsert=True)
        await self.stats.update_one({"_id": word}, {"$set": {"status": "approved"}}, upsert=True)
        self._settled.add(word)

    async def remove(self, word: str) -> bool:
        res = await self.words.delete_one({"_id": word})
        await self.stats.update_one({"_id": word}, {"$unset": {"status": ""}})
        self._settled.discard(word)
        return res.deleted_count > 0

    async def reject(self, word: str) -> None:
        await self.stats.update_one({"_id": word}, {"$set": {"status": "rejected"}}, upsert=True)
        self._settled.add(word)

    async def get(self, word: str) -> dict | None:
        return await self.stats.find_one({"_id": word})

    async def record(self, files: list[tuple[list[str], int]],
                     min_files: int, min_titles: int) -> list[dict]:
        """Count tag-area words of a batch [(words, title hash)]; return newly suspicious ones."""
        counts: dict[str, int] = {}
        titles: dict[str, set[int]] = {}
        for words, title_hash in files:
            for word in set(words) - self._settled:
                counts[word] = counts.get(word, 0) + 1
                titles.setdefault(word, set()).add(title_hash)
        if not counts:
            return []
        await self.stats.bulk_write([UpdateOne({"_id": word}, [{"$set": {
            "count": {"$add": [{"$ifNull": ["$count", 0]}, n]},
            "titles": {"$slice": [{"$setUnion": [{"$ifNull": ["$titles", []]}, list(titles[word])]},
                                  _MAX_TITLES]}}}], upsert=True) for word, n in counts.items()], ordered=False)
        ready = await self.stats.find({
            "_id": {"$in": list(counts)}, "status": {"$exists": False}, "count": {"$gte": min_files},
            f"titles.{max(min_titles - 1, 0)}": {"$exists": True}}).to_list(length=None)
        promoted = []
        for doc in ready:                       # rare: only words that just crossed the line
            res = await self.stats.update_one({"_id": doc["_id"], "status": {"$exists": False}},
                                              {"$set": {"status": "pending"}})
            if res.modified_count:
                self._settled.add(doc["_id"])
                promoted.append({"word": doc["_id"], "count": doc["count"], "titles": len(doc["titles"])})
        return promoted


class PostersRepo:
    """Poster overrides per title (and an optional default poster)."""

    def __init__(self, db) -> None:
        self.col = db.poster_overrides
        self.settings = db.settings

    @staticmethod
    def key(title_norm: str, year: int | None) -> str:
        return f"{title_norm}|{year or ''}"

    async def get(self, title_norm: str, year: int | None) -> dict | None:
        keys = [self.key(title_norm, year), self.key(title_norm, None)]
        rows = {r["_id"]: r for r in await self.col.find({"_id": {"$in": keys}}).to_list(length=2)}
        return rows.get(keys[0]) or rows.get(keys[1])

    async def _set(self, title_norm: str, year: int | None, title: str, fields: dict) -> None:
        await self.col.update_one({"_id": self.key(title_norm, year)},
                                  {"$set": {"title": title, "year": year, **fields}}, upsert=True)

    async def set_photo(self, title_norm, year, title, photo_id: str) -> None:
        await self._set(title_norm, year, title, {"photo_id": photo_id, "blocked": False})

    async def set_blocked(self, title_norm, year, title) -> None:
        await self._set(title_norm, year, title, {"blocked": True})

    async def set_tmdb(self, title_norm, year, title, tmdb_id: int, kind: str) -> None:
        await self._set(title_norm, year, title, {"tmdb_id": tmdb_id, "kind": kind})

    async def delete(self, title_norm: str, year: int | None) -> bool:
        return (await self.col.delete_one({"_id": self.key(title_norm, year)})).deleted_count > 0

    async def default_poster(self) -> str | None:
        row = await self.settings.find_one({"_id": "default_poster"})
        return row["photo_id"] if row else None

    async def set_default_poster(self, photo_id: str) -> None:
        await self.settings.update_one({"_id": "default_poster"},
                                       {"$set": {"photo_id": photo_id}}, upsert=True)
