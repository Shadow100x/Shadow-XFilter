"""Connected storage channels and the persistent auto-delete queue."""
from __future__ import annotations


class ChannelsRepo:
    def __init__(self, db) -> None:
        self.col = db.channels

    async def add(self, chat_id: int, title: str) -> None:
        await self.col.update_one({"_id": chat_id}, {"$set": {"title": title}}, upsert=True)

    async def remove(self, chat_id: int) -> bool:
        res = await self.col.delete_one({"_id": chat_id})
        return res.deleted_count > 0

    async def all(self) -> list[dict]:
        return await self.col.find({}).to_list(length=None)


class ScheduleRepo:
    """Implements services.scheduler.ScheduleStore on MongoDB."""

    def __init__(self, db) -> None:
        self.col = db.scheduled_deletes

    async def add(self, chat_id: int, message_ids: list[int], delete_at: float) -> None:
        await self.col.insert_one({"chat_id": chat_id, "message_ids": message_ids,
                                   "delete_at": delete_at})

    async def fetch_due(self, now: float, limit: int) -> list[dict]:
        return await (self.col.find({"delete_at": {"$lte": now}})
                      .sort("delete_at", 1).limit(limit).to_list(length=limit))

    async def remove(self, job_ids: list) -> None:
        await self.col.delete_many({"_id": {"$in": job_ids}})

    async def pending(self) -> int:
        return await self.col.estimated_document_count()


class FlagsRepo:
    """Owner-changed runtime settings (one document)."""

    def __init__(self, db) -> None:
        self.col = db.settings

    async def load(self) -> dict:
        row = await self.col.find_one({"_id": "flags"}) or {}
        row.pop("_id", None)
        return row

    async def set(self, key: str, value) -> None:
        await self.col.update_one({"_id": "flags"}, {"$set": {key: value}}, upsert=True)
