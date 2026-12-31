"""Groups: approval status and per-chat settings."""
from __future__ import annotations

from datetime import datetime, timezone

SETTING_KEYS = ("auto_filter", "auto_delete", "button_mode", "link_results", "digest", "latest_digest", "release_digest", "top_poster", "font")


class ChatsRepo:
    def __init__(self, db, defaults: dict) -> None:
        self.col = db.chats
        self.defaults = {k: defaults[k] for k in SETTING_KEYS}
        self._settings: dict[int, dict] = {}

    async def load_approved(self) -> set[int]:
        rows = await self.col.find({"status": "approved"}, {"_id": 1}).to_list(length=None)
        return {r["_id"] for r in rows}

    async def mark_pending(self, chat_id: int, title: str) -> str:
        """Register a chat the bot was added to; return its resulting status."""
        doc = await self.col.find_one({"_id": chat_id})
        if doc is None:
            await self.col.insert_one({"_id": chat_id, "title": title, "status": "pending",
                                       "added_at": datetime.now(timezone.utc), "settings": {}})
            return "pending"
        status = "pending" if doc["status"] == "left" else doc["status"]
        await self.col.update_one({"_id": chat_id}, {"$set": {"title": title, "status": status}})
        return status

    async def set_status(self, chat_id: int, status: str, reason: str = "") -> None:
        await self.col.update_one({"_id": chat_id},
                                  {"$set": {"status": status, "reason": reason}}, upsert=True)

    async def get(self, chat_id: int) -> dict | None:
        return await self.col.find_one({"_id": chat_id})

    async def list(self, statuses: tuple[str, ...], limit: int = 30) -> list[dict]:
        return await (self.col.find({"status": {"$in": list(statuses)}})
                      .sort("added_at", -1).limit(limit).to_list(length=limit))

    async def count(self, status: str) -> int:
        return await self.col.count_documents({"status": status})

    async def settings(self, chat_id: int) -> dict:
        cached = self._settings.get(chat_id)
        if cached is None:
            doc = await self.col.find_one({"_id": chat_id}, {"settings": 1}) or {}
            cached = {**self.defaults, **doc.get("settings", {})}
            if len(self._settings) > 5000:
                self._settings.clear()
            self._settings[chat_id] = cached
        return cached

    def set_default(self, key: str, value) -> None:
        """Change a default for groups that have no override of their own."""
        self.defaults[key] = value
        self._settings.clear()

    async def digest_claim(self, chat_id: int, kind: str, key: str) -> bool:
        """True exactly once per chat and period, even across restarts."""
        res = await self.col.update_one(
            {"_id": chat_id, f"digest_last.{kind}": {"$ne": key}},
            {"$set": {f"digest_last.{kind}": key}})
        return res.modified_count > 0

    async def set_setting(self, chat_id: int, key: str, value) -> None:
        if key not in SETTING_KEYS:
            raise KeyError(key)
        await self.col.update_one({"_id": chat_id}, {"$set": {f"settings.{key}": value}},
                                  upsert=True)
        self._settings.pop(chat_id, None)
