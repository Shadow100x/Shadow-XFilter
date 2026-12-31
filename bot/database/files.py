"""Indexed files, spread over every configured database."""
from __future__ import annotations

import asyncio

from pymongo import UpdateOne
from pymongo.errors import BulkWriteError

from bot.services.search.indexer import release_key, slim
from bot.database.pool import DbPool

_COUNT_CAP = 2000  # stop counting here; keeps broad queries cheap


class FilesRepo:
    def __init__(self, pool: DbPool) -> None:
        self.pool = pool

    async def save_batch(self, docs: list[dict], dedupe: bool = True,
                         titles_later: dict | None = None) -> dict:
        """Store many files with a handful of queries.

        A file that is already stored is refreshed (new thumbnail or caption) and counted
        as a duplicate. With `dedupe`, a re-upload with the same name and exact size
        is counted as a duplicate too; nothing stored is ever removed here.
        """
        result = {"saved": [], "duplicate": 0}
        if not docs:
            return result
        latest = {d["_id"]: d for d in docs}
        result["duplicate"] = len(docs) - len(latest)
        known: set[str] = set()
        for db in self.pool.dbs:
            rows = await db.files.find({"_id": {"$in": list(latest)}},
                                       {"cover": 1, "caption": 1, "message_id": 1}).to_list(length=len(latest))
            for row in rows:
                known.add(row["_id"])
            updates = [u for row in rows if (u := self._refresh(row, latest[row["_id"]]))]
            if updates:
                await db.files.bulk_write(updates, ordered=False)
        fresh = [d for d in latest.values() if d["_id"] not in known]
        result["duplicate"] += len(known)
        if dedupe:                       # identical files inside one batch: keep one
            kept = {(release_key(d["file_name"]), d["file_size"]): d for d in fresh}
            result["duplicate"] += len(fresh) - len(kept)
            fresh = list(kept.values())
        if dedupe and fresh:             # same name and size as a stored file: already indexed
            stored: set[tuple[str, int]] = set()
            query = {"title_norm": {"$in": list({d["title_norm"] for d in fresh})},
                     "file_size": {"$in": list({d["file_size"] for d in fresh})}}
            for db in self.pool.dbs:
                rows = await db.files.find(query, {"file_name": 1, "file_size": 1}).to_list(length=None)
                stored |= {(release_key(r["file_name"]), r["file_size"]) for r in rows}
            new = [d for d in fresh if (release_key(d["file_name"]), d["file_size"]) not in stored]
            result["duplicate"] += len(fresh) - len(new)
            fresh = new
        if not fresh:
            return result
        targets = await self.pool.files_dbs()
        parts = [fresh[i::len(targets)] for i in range(len(targets))]

        async def insert(idx: int, part: list[dict]) -> list[dict]:
            if not part:
                return []
            try:
                await self.pool.dbs[idx].files.insert_many([slim(d) for d in part], ordered=False)
            except BulkWriteError as exc:
                bad = {e["index"] for e in exc.details.get("writeErrors", [])}
                return [d for i, d in enumerate(part) if i not in bad]
            return part

        done = await asyncio.gather(*(insert(i, p) for i, p in zip(targets, parts)))
        saved = [d for part in done for d in part]
        result["per_db"] = max(len(part) for part in done)   # busiest database, for pacing
        result["duplicate"] += len(fresh) - len(saved)
        result["saved"] = saved
        titles: dict[str, tuple[str, int]] = {}
        for d in saved:
            title, n = titles.get(d["title_norm"], (d["title"], 0))
            titles[d["title_norm"]] = (d["title"], n + 1)
        if titles_later is not None:     # bulk indexing writes the title list in one go
            for norm, (title, n) in titles.items():
                titles_later[norm] = (title, titles_later.get(norm, ("", 0))[1] + n)
        elif saved:
            await self._bump_titles(titles)
        return result

    @staticmethod
    def _refresh(old: dict, new: dict) -> UpdateOne | None:
        """The same file was posted or edited again: keep its newest thumbnail and caption."""
        same_post = old.get("message_id") == new["message_id"]
        changed = [k for k in ("cover", "caption") if bool(old.get(k)) != bool(new.get(k))
                   or (same_post and old.get(k) != new.get(k))]
        if not changed and same_post:
            return None
        sets = {k: new[k] for k in ("file_id", "chat_id", "message_id", "cover", "caption") if new.get(k)}
        update: dict = {"$set": sets}
        unsets = {k: "" for k in ("cover", "caption") if not new.get(k)}
        if unsets:
            update["$unset"] = unsets
        return UpdateOne({"_id": old["_id"]}, update)

    async def flush_titles(self, titles: dict[str, tuple[str, int]]) -> None:
        await self._bump_titles(titles)

    async def _bump_titles(self, titles: dict[str, tuple[str, int]]) -> None:
        ops = [UpdateOne({"_id": norm}, {"$set": {"title": title}, "$inc": {"n": n}}, upsert=True)
               for norm, (title, n) in titles.items()]
        if ops:
            await self.pool.primary.titles.bulk_write(ops, ordered=False)

    async def get(self, unique_id: str) -> dict | None:
        docs = await asyncio.gather(*(db.files.find_one({"_id": unique_id}) for db in self.pool.dbs))
        return next((doc for doc in docs if doc), None)

    @staticmethod
    def _query(tokens: list[str], series: bool | None,
               filt: dict | None, skip: str | None = None) -> dict:
        flt: dict = {"tokens": {"$all": tokens}}
        if series is not None:
            flt["is_series"] = series
        for key, field in (("quality", "quality"), ("language", "languages"), ("season", "season"),
                           ("episode", "episode"), ("year", "year")):
            if filt and filt.get(key) is not None and key != skip:
                flt[field] = filt[key]
        return flt

    async def _aggregate_all(self, pipeline: list[dict]) -> list[list[dict]]:
        async def one(db):
            return await (await db.files.aggregate(pipeline)).to_list(length=None)

        return await asyncio.gather(*(one(db) for db in self.pool.dbs))

    async def facets(self, tokens: list[str], field: str, filt: dict | None = None) -> list:
        """Values of quality/language/season/episode/year present in the results."""
        column = {"language": "languages"}.get(field, field)
        pipeline: list[dict] = [{"$match": self._query(tokens, None, filt, skip=field)}]
        if column == "languages":
            pipeline.append({"$unwind": "$languages"})
        pipeline += [{"$match": {column: {"$ne": None}}}, {"$group": {"_id": f"${column}"}}]
        results = await self._aggregate_all(pipeline)
        return list({r["_id"] for rows in results for r in rows})

    async def search(self, tokens: list[str], offset: int, limit: int, *,
                     series: bool | None = None,
                     filt: dict | None = None, exact: list[str] | None = None) -> tuple[list[dict], int]:
        """Exact title matches first, then newest first; plus the (capped) total."""
        flt = self._query(tokens, series, filt)
        fetch = offset + limit

        exact = exact or []
        pipeline = [{"$match": flt},
                    {"$addFields": {"exact": {"$in": ["$title_norm", exact]}}},
                    {"$sort": {"exact": -1, "indexed_at": -1, "_id": 1}},
                    {"$limit": fetch}]

        async def one(db):
            total = await db.files.count_documents(flt, limit=_COUNT_CAP)
            docs = await (await db.files.aggregate(pipeline)).to_list(length=fetch)
            return total, docs

        results = await asyncio.gather(*(one(db) for db in self.pool.dbs))
        total = sum(r[0] for r in results)
        merged = sorted((d for r in results for d in r[1]),
                        key=lambda d: (d.get("exact", False), d["indexed_at"]), reverse=True)
        return merged[offset:offset + limit], total

    async def counts(self) -> list[int]:
        return await asyncio.gather(*(db.files.estimated_document_count() for db in self.pool.dbs))

    async def all_titles(self, limit: int) -> list[tuple[str, str]]:
        rows = await (self.pool.primary.titles.find({}, {"title": 1})
                      .limit(limit).to_list(length=limit))
        return [(r["_id"], r["title"]) for r in rows]

    async def delete_docs(self, db, docs: list[dict]) -> int:
        """Remove documents we already hold (index only; the channel posts are untouched)."""
        if not docs:
            return 0
        removed = (await db.files.delete_many({"_id": {"$in": [d["_id"] for d in docs]}})).deleted_count
        drop: dict[str, int] = {}
        for d in docs:
            drop[d["title_norm"]] = drop.get(d["title_norm"], 0) + 1
        titles = self.pool.primary.titles
        await titles.bulk_write([UpdateOne({"_id": norm}, {"$inc": {"n": -n}}) for norm, n in drop.items()],
                                ordered=False)
        await titles.delete_many({"_id": {"$in": list(drop)}, "n": {"$lte": 0}})
        return removed

    async def duplicate_groups(self, db) -> list[dict]:
        """Files of one title with exactly the same size (candidates for duplicates)."""
        pipeline = [{"$group": {"_id": {"t": "$title_norm", "s": "$file_size"},
                                "n": {"$sum": 1}, "ids": {"$push": "$_id"}}},
                    {"$match": {"n": {"$gt": 1}}}]
        cursor = await db.files.aggregate(pipeline, allowDiskUse=True)
        return await cursor.to_list(length=None)

    async def bump_downloads(self, unique_id: str) -> None:
        await asyncio.gather(*(db.files.update_one({"_id": unique_id}, {"$inc": {"downloads": 1}})
                               for db in self.pool.dbs))

    async def top_titles(self, since, series: bool, limit: int = 10) -> list[dict]:
        """Most-delivered titles among files indexed since `since` (ties: newest first)."""
        pipeline = [
            {"$match": {"indexed_at": {"$gte": since}, "is_series": series}},
            {"$group": {"_id": "$title_norm", "title": {"$first": "$title"},
                        "year": {"$max": "$year"}, "downloads": {"$sum": {"$ifNull": ["$downloads", 0]}},
                        "newest": {"$max": "$indexed_at"}, "qualities": {"$addToSet": "$quality"},
                        "languages": {"$push": "$languages"}}}]
        merged: dict[str, dict] = {}
        for rows in await self._aggregate_all(pipeline):
            for r in rows:
                m = merged.setdefault(r["_id"], {
                    "title_norm": r["_id"], "title": r["title"], "year": r["year"], "downloads": 0,
                    "newest": r["newest"], "qualities": set(), "languages": set()})
                m["downloads"] += r["downloads"]
                m["newest"] = max(m["newest"], r["newest"])
                m["year"] = m["year"] or r["year"]
                m["qualities"] |= {q for q in r["qualities"] if q}
                m["languages"] |= {lang for langs in r["languages"] for lang in langs}
        ranked = sorted(merged.values(), key=lambda m: (m["downloads"], m["newest"]), reverse=True)
        return ranked[:limit]

    async def seasons_overview(self, title_norm: str) -> dict[int, tuple[int, bool]]:
        """season -> (distinct episodes indexed, has a complete-season file)."""
        pipeline = [{"$match": {"title_norm": title_norm, "is_series": True,
                                "season": {"$ne": None}}},
                    {"$group": {"_id": "$season", "eps": {"$addToSet": "$episode"}}}]
        seen: dict[int, set] = {}
        packs: set[int] = set()
        for rows in await self._aggregate_all(pipeline):
            for r in rows:
                eps = seen.setdefault(r["_id"], set())
                for e in r["eps"]:
                    if e is None:
                        packs.add(r["_id"])
                    else:
                        eps.add(e)
        return {season: (len(eps), season in packs) for season, eps in seen.items()}

    async def titles_present(self, norms: list[str]) -> set[str]:
        """Which of these normalised titles exist in the library (one query)."""
        rows = await self.pool.primary.titles.find({"_id": {"$in": norms}}, {"_id": 1}).to_list(
            length=len(norms))
        return {r["_id"] for r in rows}

    async def latest_titles(self, series: bool, limit: int = 10) -> list[dict]:
        """Newest additions, one entry per title."""
        flt = {"is_series": series}
        found = await asyncio.gather(*(db.files.find(flt).sort("indexed_at", -1).limit(limit * 8)
                                       .to_list(length=limit * 8) for db in self.pool.dbs))
        docs = [d for rows in found for d in rows]
        docs.sort(key=lambda d: d["indexed_at"], reverse=True)
        out: dict[str, dict] = {}
        for d in docs:
            e = out.get(d["title_norm"])
            if e is None:
                if len(out) == limit:
                    continue
                e = out[d["title_norm"]] = {"title_norm": d["title_norm"], "title": d["title"],
                                            "year": d.get("year"), "qualities": set(), "languages": set()}
            if d.get("quality"):
                e["qualities"].add(d["quality"])
            e["languages"].update(d.get("languages") or [])
        return list(out.values())

    async def count(self, flt: dict) -> int:
        return sum(await asyncio.gather(*(db.files.count_documents(flt) for db in self.pool.dbs)))

    async def sample(self, flt: dict, limit: int = 5) -> list[dict]:
        out: list[dict] = []
        for db in self.pool.dbs:
            out += await db.files.find(flt).limit(limit).to_list(length=limit)
        return out[:limit]

    async def bump_counter(self, name: str, by: int = 1) -> None:
        await self.pool.primary.settings.update_one({"_id": "counters"}, {"$inc": {name: by}},
                                                    upsert=True)

    async def counters(self) -> dict:
        return await self.pool.primary.settings.find_one({"_id": "counters"}) or {}

    async def iter_batches(self, flt: dict, batch: int = 300):
        """Yield (db, [docs]) pages in _id order across every database."""
        for db in self.pool.dbs:
            last = None
            while True:
                q = dict(flt)
                if last is not None:
                    q["_id"] = {"$gt": last}
                docs = await db.files.find(q).sort("_id", 1).limit(batch).to_list(length=batch)
                if not docs:
                    break
                yield db, docs
                last = docs[-1]["_id"]

    async def apply_update(self, db, old: dict, sets: dict, unsets: list[str]) -> None:
        update: dict = {}
        if sets:
            update["$set"] = sets
        if unsets:
            update["$unset"] = {k: "" for k in unsets}
        if not update:
            return
        await db.files.update_one({"_id": old["_id"]}, update)
        new_norm = sets.get("title_norm")
        if new_norm and new_norm != old["title_norm"]:
            await self._bump_title(old["title_norm"], old["title"], -1)
            await self._bump_title(new_norm, sets.get("title", old["title"]), 1)

    async def _bump_title(self, norm: str, title: str, delta: int) -> None:
        titles = self.pool.primary.titles
        await titles.update_one({"_id": norm}, {"$set": {"title": title}, "$inc": {"n": delta}},
                                upsert=True)
        if delta < 0:
            await titles.delete_one({"_id": norm, "n": {"$lte": 0}})
