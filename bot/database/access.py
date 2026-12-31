"""Premium, verification, redeem codes, payments, referrals and force-subscribe data."""
from __future__ import annotations

import secrets
import time
from datetime import datetime, timedelta, timezone

from pymongo import ReturnDocument


def _now() -> datetime:
    """Naive UTC, matching what MongoDB hands back."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PremiumRepo:
    def __init__(self, db) -> None:
        self.col = db.premium
        self._cache: dict[int, tuple[float, datetime | None]] = {}

    async def expiry(self, user_id: int, fresh: bool = False) -> datetime | None:
        hit = self._cache.get(user_id)
        if hit and not fresh and time.monotonic() - hit[0] < 60:
            return hit[1]
        row = await self.col.find_one({"_id": user_id}, {"expires_at": 1})
        exp = row["expires_at"] if row else None
        if len(self._cache) > 5000:
            self._cache.clear()
        self._cache[user_id] = (time.monotonic(), exp)
        return exp

    async def is_active(self, user_id: int) -> bool:
        exp = await self.expiry(user_id)
        return exp is not None and exp > _now()

    async def grant(self, user_id: int, days: int, source: str) -> datetime:
        """Add days on top of any remaining premium time."""
        now = _now()
        current = await self.expiry(user_id, fresh=True)
        new = (current if current and current > now else now) + timedelta(days=days)
        await self.col.update_one(
            {"_id": user_id},
            {"$set": {"expires_at": new, "source": source, "reminded": [], "expired_notified": False},
             "$setOnInsert": {"since": now}}, upsert=True)
        self._cache[user_id] = (time.monotonic(), new)
        return new

    async def trial(self, user_id: int, minutes: int, reminder_days: tuple[int, ...]) -> bool:
        """A short free trial, once per user. False if it was already used."""
        claimed = await self.col.database.trials.update_one(
            {"_id": user_id}, {"$setOnInsert": {"at": _now()}}, upsert=True)
        if claimed.upserted_id is None:
            return False
        now = _now()
        new = now + timedelta(minutes=minutes)
        await self.col.update_one(           # no "expires in N days" reminders for a trial
            {"_id": user_id},
            {"$set": {"expires_at": new, "source": "trial", "reminded": list(reminder_days),
                      "expired_notified": False}, "$setOnInsert": {"since": now}}, upsert=True)
        self._cache[user_id] = (time.monotonic(), new)
        return True

    async def revoke(self, user_id: int) -> bool:
        self._cache.pop(user_id, None)
        return (await self.col.delete_one({"_id": user_id})).deleted_count > 0

    async def active(self, limit: int = 50) -> list[dict]:
        return await (self.col.find({"expires_at": {"$gt": _now()}}).sort("expires_at", 1)
                      .limit(limit).to_list(length=limit))

    async def count_active(self) -> int:
        return await self.col.count_documents({"expires_at": {"$gt": _now()}})

    async def due_reminders(self, day: int) -> list[dict]:
        """Users expiring within `day` days who have not had that reminder yet."""
        now = _now()
        return await self.col.find(
            {"expires_at": {"$gt": now, "$lte": now + timedelta(days=day)},
             "reminded": {"$ne": day}}).to_list(length=500)

    async def mark_reminded(self, user_id: int, day: int, all_days: tuple[int, ...]) -> None:
        larger = [d for d in all_days if d >= day]
        await self.col.update_one({"_id": user_id}, {"$addToSet": {"reminded": {"$each": larger}}})

    async def due_expired(self) -> list[dict]:
        return await self.col.find({"expires_at": {"$lte": _now()},
                                    "expired_notified": {"$ne": True}}).to_list(length=500)

    async def mark_expired(self, user_id: int) -> None:
        await self.col.update_one({"_id": user_id}, {"$set": {"expired_notified": True}})


class VerifyRepo:
    """Staged verification: each completed stage opens a window of access."""

    def __init__(self, db) -> None:
        self.state = db.verify
        self.tokens = db.verify_tokens

    async def _get(self, user_id: int) -> dict:
        return await self.state.find_one({"_id": user_id}) or {}

    async def has_access(self, user_id: int) -> bool:
        until = (await self._get(user_id)).get("access_until")
        return until is not None and until > _now()

    async def next_stage(self, user_id: int) -> int:
        return (await self._get(user_id)).get("stage", 1)

    async def issue(self, user_id: int, stage: int, pending_file: str | None, minutes: int) -> str:
        token = secrets.token_urlsafe(9)
        now = _now()
        await self.tokens.insert_one({
            "_id": token, "user_id": user_id, "stage": stage, "pending_file": pending_file,
            "created_at": now, "expires_at": now + timedelta(minutes=minutes), "used": False})
        return token

    async def complete(self, token: str, user_id: int, min_seconds: int, gaps: tuple[float, ...],
                       stages: int) -> tuple[str, dict | None]:
        """Returns (result, token document). Result: ok|invalid|wrong_user|used|too_fast."""
        t = await self.tokens.find_one({"_id": token})
        if t is None or t["expires_at"] < _now():
            return "invalid", None
        if t["user_id"] != user_id:
            return "wrong_user", None
        if t["used"]:
            return "used", None
        if (_now() - t["created_at"]).total_seconds() < min_seconds:
            return "too_fast", t
        claimed = await self.tokens.find_one_and_update(
            {"_id": token, "used": False}, {"$set": {"used": True}})
        if claimed is None:
            return "used", None
        hours = gaps[min(t["stage"], len(gaps)) - 1]
        await self.state.update_one(
            {"_id": user_id},
            {"$set": {"access_until": _now() + timedelta(hours=hours),
                      "stage": t["stage"] % stages + 1, "last_verified": _now()}}, upsert=True)
        t["hours"] = hours
        return "ok", t


class CodesRepo:
    def __init__(self, db) -> None:
        self.col = db.redeem_codes

    async def create(self, days: int, count: int) -> list[str]:
        codes = []
        for _ in range(count):
            raw = secrets.token_hex(4).upper()
            code = f"{raw[:4]}-{raw[4:]}"
            await self.col.insert_one({"_id": code, "days": days, "uses_left": 1, "used_by": [],
                                       "created_at": _now()})
            codes.append(code)
        return codes

    async def redeem(self, code: str, user_id: int) -> dict | None:
        return await self.col.find_one_and_update(
            {"_id": code.upper(), "uses_left": {"$gt": 0}, "used_by": {"$ne": user_id}},
            {"$inc": {"uses_left": -1}, "$push": {"used_by": user_id}},
            return_document=ReturnDocument.AFTER)


class PaymentsRepo:
    def __init__(self, db) -> None:
        self.col = db.payments

    async def create(self, user_id: int, days: int, amount: int, method: str, status: str = "pending") -> str:
        res = await self.col.insert_one({"user_id": user_id, "days": days, "amount": amount,
                                         "method": method, "status": status, "created_at": _now()})
        return str(res.inserted_id)

    async def get(self, payment_id: str) -> dict | None:
        from bson import ObjectId
        try:
            return await self.col.find_one({"_id": ObjectId(payment_id)})
        except Exception:
            return None

    async def set_status(self, payment_id: str, status: str, **extra) -> dict | None:
        """Move a payment out of 'pending' exactly once; returns the updated document."""
        from bson import ObjectId
        return await self.col.find_one_and_update(
            {"_id": ObjectId(payment_id), "status": "pending"},
            {"$set": {"status": status, **extra}}, return_document=ReturnDocument.AFTER)

    async def record_paid(self, user_id: int, days: int, amount: int, charge_id: str) -> None:
        await self.col.insert_one({"user_id": user_id, "days": days, "amount": amount, "method": "stars",
                                   "status": "paid", "charge_id": charge_id, "created_at": _now()})

    async def last_paid_stars(self, user_id: int) -> dict | None:
        return await self.col.find_one({"user_id": user_id, "method": "stars", "status": "paid"},
                                       sort=[("created_at", -1)])

    async def mark_refunded(self, doc_id) -> None:
        await self.col.update_one({"_id": doc_id}, {"$set": {"status": "refunded"}})


class ReferralsRepo:
    def __init__(self, db) -> None:
        self.col = db.referrals

    async def credit(self, referrer_id: int, target: int) -> tuple[int, int]:
        """Count one referral; returns (total referrals, newly earned rewards)."""
        doc = await self.col.find_one_and_update(
            {"_id": referrer_id}, {"$inc": {"count": 1}, "$setOnInsert": {"rewarded": 0}},
            upsert=True, return_document=ReturnDocument.AFTER)
        due = doc["count"] // target
        before = await self.col.find_one_and_update(
            {"_id": referrer_id, "rewarded": {"$lt": due}}, {"$set": {"rewarded": due}},
            return_document=ReturnDocument.BEFORE)
        return doc["count"], (due - before["rewarded"]) if before else 0

    async def count(self, referrer_id: int) -> int:
        return (await self.col.find_one({"_id": referrer_id}) or {}).get("count", 0)


class FsubRepo:
    def __init__(self, db) -> None:
        self.col = db.fsub_channels
        self.requests = db.join_requests

    async def all(self) -> list[dict]:
        return await self.col.find({}).to_list(length=None)

    async def save(self, chat_id: int, title: str, link: str, request: bool) -> None:
        await self.col.update_one({"_id": chat_id}, {"$set": {"title": title, "link": link, "request": request}},
                                  upsert=True)

    async def remove(self, chat_id: int) -> bool:
        return (await self.col.delete_one({"_id": chat_id})).deleted_count > 0

    async def add_request(self, chat_id: int, user_id: int) -> None:
        await self.requests.update_one({"_id": f"{chat_id}:{user_id}"}, {"$set": {"at": _now()}}, upsert=True)

    async def has_request(self, chat_id: int, user_id: int) -> bool:
        return await self.requests.count_documents({"_id": f"{chat_id}:{user_id}"}, limit=1) > 0
