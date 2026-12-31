"""Keyword filters (per chat and global) and the owner-edited welcome/about texts."""
from __future__ import annotations


class FiltersRepo:
    """chat_id 0 means a global filter."""

    def __init__(self, db) -> None:
        self.col = db.chat_filters

    @staticmethod
    def _id(chat_id: int, keyword: str) -> str:
        return f"{chat_id}|{keyword}"

    async def save(self, chat_id: int, keyword: str, data: dict) -> None:
        await self.col.update_one({"_id": self._id(chat_id, keyword)},
                                  {"$set": {"chat_id": chat_id, "keyword": keyword, **data}}, upsert=True)

    async def get(self, chat_id: int, keyword: str) -> dict | None:
        return await self.col.find_one({"_id": self._id(chat_id, keyword)})

    async def delete(self, chat_id: int, keyword: str) -> bool:
        return (await self.col.delete_one({"_id": self._id(chat_id, keyword)})).deleted_count > 0

    async def delete_all(self, chat_id: int) -> int:
        return (await self.col.delete_many({"chat_id": chat_id})).deleted_count

    async def keywords(self, chat_id: int) -> list[str]:
        rows = await self.col.find({"chat_id": chat_id}, {"keyword": 1}).to_list(length=None)
        return sorted((r["keyword"] for r in rows), key=len, reverse=True)


class TextsRepo:
    """Welcome and About messages: {"welcome": {text, photo_id, buttons}, "about": {...}}."""

    def __init__(self, db) -> None:
        self.col = db.settings

    async def load(self) -> dict:
        row = await self.col.find_one({"_id": "texts"}) or {}
        row.pop("_id", None)
        return row

    async def set(self, kind: str, block: dict | None) -> None:
        if block is None:
            await self.col.update_one({"_id": "texts"}, {"$unset": {kind: ""}}, upsert=True)
        else:
            await self.col.update_one({"_id": "texts"}, {"$set": {kind: block}}, upsert=True)
