"""Failed searches, kept so users can be told when the title arrives."""
from __future__ import annotations

import hashlib
import time

from datetime import datetime, timedelta, timezone

from pymongo import ReturnDocument


def _now() -> datetime:
    return datetime.now(timezone.utc)


class RequestsRepo:
    def __init__(self, db) -> None:
        self.db = db
        self.col = db.requests

    async def record(self, user_id: int, chat_id: int, name: str,
                     query: str, tokens: list[str]) -> tuple[dict, bool]:
        """Save a failed search. Returns (request, first_open_request_for_this_title)."""
        key = " ".join(sorted(tokens))
        now = _now()
        doc = await self.col.find_one_and_update(
            {"user_id": user_id, "key": key, "status": "open"},
            {"$inc": {"count": 1}, "$set": {"last_at": now}},
            return_document=ReturnDocument.AFTER)
        if doc:
            return doc, False
        fresh = await self.col.count_documents({"key": key, "status": "open"}, limit=1) == 0
        doc = {"user_id": user_id, "chat_id": chat_id, "name": name,
               "query": query[:100], "tokens": tokens, "key": key, "count": 1,
               "status": "open", "last_at": now}
        res = await self.col.insert_one(doc)
        doc["_id"] = res.inserted_id
        return doc, fresh

    async def set_channel_msg(self, request_id, channel: int, message_id: int) -> None:
        """Remember which request-channel post belongs to this request."""
        await self.col.update_one({"_id": request_id},
                                  {"$set": {"req_chat": channel, "req_msg": message_id}})

    async def channel_post(self, key: str) -> tuple[int, int] | None:
        """The request-channel post (chat, message) already made for this title, if any."""
        doc = await self.col.find_one({"key": key, "status": "open", "req_msg": {"$exists": True}},
                                      {"req_chat": 1, "req_msg": 1})
        return (doc["req_chat"], doc["req_msg"]) if doc else None

    async def match(self, doc_tokens: list[str], limit: int = 500) -> list[dict]:
        """Open requests whose every word appears in the newly indexed file."""
        return await (self.col.find({"status": "open",
                                     "tokens": {"$in": doc_tokens,
                                                "$not": {"$elemMatch": {"$nin": doc_tokens}}}})
                      .limit(limit).to_list(length=limit))

    async def open_tokens(self) -> list[set[str]]:
        """The words of every open request (one query, to filter a whole batch in memory)."""
        rows = await self.col.find({"status": "open"}, {"tokens": 1}).to_list(length=None)
        return [set(r["tokens"]) for r in rows if r.get("tokens")]

    async def claim(self, request_id) -> dict | None:
        """Remove a request before telling its user, so nobody is told twice."""
        return await self.col.find_one_and_delete({"_id": request_id})

    async def count_done(self, number: int) -> None:
        await self.db.settings.update_one({"_id": "counters"}, {"$inc": {"requests_done": number}},
                                          upsert=True)

    async def resolve(self, user_id: int, tokens: list[str]) -> None:
        await self.col.delete_many({"user_id": user_id, "key": " ".join(sorted(tokens))})

    async def delete_key(self, key: str) -> None:
        await self.col.delete_many({"key": key})

    async def open_keys(self, limit: int | None = None, skip: int = 0) -> list[str]:
        """Titles of open requests: one page in /requests order, or all of them."""
        if limit is not None:
            return [r["_id"] for r in await self.top_open(limit, skip)]
        return await self.col.distinct("key", {"status": "open"})

    async def delete_keys(self, keys: list[str]) -> None:
        await self.col.delete_many({"key": {"$in": keys}, "status": "open"})

    async def open_by_key(self, key: str) -> list[dict]:
        return await self.col.find({"key": key, "status": "open"}).to_list(length=500)

    async def set_tokens(self, request_id, tokens: list[str]) -> None:
        await self.col.update_one({"_id": request_id},
                                  {"$set": {"tokens": tokens, "key": " ".join(sorted(tokens))}})

    async def top_open(self, limit: int = 10, skip: int = 0) -> list[dict]:
        pipeline = [{"$match": {"status": "open"}},
                    {"$group": {"_id": "$key", "query": {"$first": "$query"},
                                "requests": {"$sum": "$count"}, "users": {"$sum": 1},
                                "last_at": {"$max": "$last_at"}}},
                    {"$sort": {"requests": -1, "last_at": -1, "_id": 1}},
                    {"$skip": skip}, {"$limit": limit}]
        return await (await self.col.aggregate(pipeline)).to_list(length=limit)

    async def expire(self, older_than_days: int) -> int:
        res = await self.col.delete_many({"$or": [
            {"status": {"$ne": "open"}},
            {"last_at": {"$lt": _now() - timedelta(days=older_than_days)}}]})
        return res.deleted_count

    async def counts(self) -> dict[str, int]:
        keys = await (await self.col.aggregate(
            [{"$group": {"_id": "$key"}}, {"$count": "n"}])).to_list(length=1)
        done = await self.db.settings.find_one({"_id": "counters"}) or {}
        return {"open": keys[0]["n"] if keys else 0, "notified": done.get("requests_done", 0)}


class AliasesRepo:
    """alias (normalised query) -> canonical title."""

    def __init__(self, db) -> None:
        self.col = db.aliases

    async def all(self) -> list[dict]:
        return await self.col.find({}).to_list(length=None)

    async def set(self, alias_key: str, alias_text: str, title: str) -> None:
        await self.col.update_one({"_id": alias_key},
                                  {"$set": {"alias": alias_text, "title": title}}, upsert=True)

    async def remove(self, alias_key: str) -> bool:
        return (await self.col.delete_one({"_id": alias_key})).deleted_count > 0


class LinksRepo:
    """Deep-link records: start=s_<id> searches these tokens, n_<id> requests them.

    The id is derived from the content, so a title has one record however often it is listed.
    """

    TTL_DAYS = 180

    def __init__(self, db) -> None:
        self.col = db.links
        self._fresh: dict[str, float] = {}          # ids written during the last day

    async def create(self, tokens: list[str], title: str) -> str:
        link_id = hashlib.sha1(f"{title}|{' '.join(tokens)}".encode()).hexdigest()[:20]
        if time.monotonic() - self._fresh.get(link_id, -1e9) > 86400:
            await self.col.update_one({"_id": link_id}, {"$set": {
                "tokens": tokens, "title": title,
                "expires_at": _now() + timedelta(days=self.TTL_DAYS)}}, upsert=True)
            if len(self._fresh) > 5000:
                self._fresh.clear()
            self._fresh[link_id] = time.monotonic()
        return link_id

    async def get(self, link_id: str) -> dict | None:
        return await self.col.find_one({"_id": link_id})


class RoutesRepo:
    """index channel -> update channels (admin-managed; env routes are merged in memory)."""

    def __init__(self, db) -> None:
        self.col = db.routes

    async def all(self) -> dict[int, list[int]]:
        rows = await self.col.find({}).to_list(length=None)
        return {r["_id"]: list(r["targets"]) for r in rows}

    async def add(self, source: int, target: int) -> None:
        await self.col.update_one({"_id": source}, {"$addToSet": {"targets": target}}, upsert=True)

    async def remove(self, source: int, target: int | None = None) -> bool:
        if target is None:
            return (await self.col.delete_one({"_id": source})).deleted_count > 0
        res = await self.col.update_one({"_id": source}, {"$pull": {"targets": target}})
        await self.col.delete_one({"_id": source, "targets": {"$size": 0}})
        return res.modified_count > 0


class PostedRepo:
    """The update-channel post of each title, so new files edit it. Expires by itself."""

    def __init__(self, db) -> None:
        self.col = db.posted

    async def get(self, key: str) -> dict | None:
        row = await self.col.find_one({"_id": key, "expires_at": {"$gt": _now()}})
        return row if row and "message_id" in row else None

    async def save(self, key: str, message_id: int, photo: bool, summary: dict, hours: int) -> None:
        if hours <= 0:
            return
        await self.col.update_one({"_id": key}, {"$set": {
            "message_id": message_id, "photo": photo, "summary": summary,
            "expires_at": _now() + timedelta(hours=hours)}}, upsert=True)
