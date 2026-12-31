"""Bot users and bans."""
from __future__ import annotations

from datetime import datetime, timezone


class UsersRepo:
    def __init__(self, db) -> None:
        self.col = db.users
        self._names: dict[int, str] = {}      # people seen since start-up, to avoid re-reading

    async def add(self, user_id: int, name: str) -> bool:
        """Record a user who talked to the bot in PM (so DMs to them work).

        Returns True when the user was new.
        """
        if len(self._names) >= 10_000:
            self._names.clear()
        self._names[user_id] = name
        res = await self.col.update_one(
            {"_id": user_id},
            {"$setOnInsert": {"first_seen": datetime.now(timezone.utc)},
             "$set": {"name": name, "started": True},
             "$unset": {"blocked": ""}},
            upsert=True)
        return res.upserted_id is not None

    async def set_referrer(self, user_id: int, referrer_id: int) -> bool:
        """Remember who invited a brand-new user (only once)."""
        res = await self.col.update_one({"_id": user_id, "referred_by": {"$exists": False}},
                                        {"$set": {"referred_by": referrer_id}})
        return res.modified_count > 0

    async def exists(self, user_id: int) -> bool:
        return await self.col.count_documents({"_id": user_id}, limit=1) > 0

    async def name(self, user_id: int) -> str:
        if user_id in self._names:
            return self._names[user_id]
        row = await self.col.find_one({"_id": user_id}, {"name": 1})
        return (row or {}).get("name", "")

    async def is_started(self, user_id: int) -> bool:
        return await self.col.count_documents({"_id": user_id, "started": True}, limit=1) > 0

    async def mark_blocked(self, user_id: int) -> None:
        await self.col.update_one({"_id": user_id}, {"$set": {"started": False, "blocked": True}})

    async def started_ids(self, batch: int = 1000):
        """Yield ids of users who can receive messages (started, not banned)."""
        last = None
        while True:
            q: dict = {"started": True, "banned": {"$ne": True}}
            if last is not None:
                q["_id"] = {"$gt": last}
            rows = await self.col.find(q, {"_id": 1}).sort("_id", 1).limit(batch).to_list(length=batch)
            if not rows:
                return
            for row in rows:
                yield row["_id"]
            last = rows[-1]["_id"]

    async def count_started(self) -> int:
        return await self.col.count_documents({"started": True, "banned": {"$ne": True}})

    async def filter_started(self, ids: list[int]) -> list[int]:
        rows = await self.col.find({"_id": {"$in": ids}, "started": True, "banned": {"$ne": True}},
                                   {"_id": 1}).to_list(length=len(ids))
        return [r["_id"] for r in rows]

    async def stats(self) -> dict[str, int]:
        return {"total": await self.col.estimated_document_count(),
                "started": await self.col.count_documents({"started": True}),
                "blocked": await self.col.count_documents({"blocked": True}),
                "banned": await self.col.count_documents({"banned": True})}

    async def banned_list(self, limit: int = 50) -> list[dict]:
        return await self.col.find({"banned": True}).limit(limit).to_list(length=limit)

    async def iter_all(self, batch: int = 1000):
        last = None
        while True:
            q = {} if last is None else {"_id": {"$gt": last}}
            rows = await self.col.find(q).sort("_id", 1).limit(batch).to_list(length=batch)
            if not rows:
                return
            for row in rows:
                yield row
            last = rows[-1]["_id"]

    async def blocked_count(self) -> int:
        return await self.col.count_documents({"blocked": True})

    async def ban(self, user_id: int, reason: str = "") -> None:
        await self.col.update_one(
            {"_id": user_id},
            {"$set": {"banned": True, "ban_reason": reason},
             "$setOnInsert": {"first_seen": datetime.now(timezone.utc)}},
            upsert=True)

    async def unban(self, user_id: int) -> bool:
        res = await self.col.update_one({"_id": user_id}, {"$set": {"banned": False}})
        return res.matched_count > 0

    async def banned_ids(self) -> set[int]:
        rows = await self.col.find({"banned": True}, {"_id": 1}).to_list(length=None)
        return {r["_id"] for r in rows}

    async def count(self) -> int:
        return await self.col.estimated_document_count()

    async def banned_count(self) -> int:
        return await self.col.count_documents({"banned": True})
