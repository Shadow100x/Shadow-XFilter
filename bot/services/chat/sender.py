"""Every outgoing Telegram call goes through here: rate limits + FloodWait retry."""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable

from pyrogram.errors import FloodWait

from bot.services.chat.ratelimit import RateLimiter

log = logging.getLogger(__name__)


class Sender:
    def __init__(self, limiter: RateLimiter | None = None, max_retries: int = 3) -> None:
        self.limiter = limiter or RateLimiter()
        self.max_retries = max_retries

    async def call(self, chat_id: int, fn: Callable[..., Awaitable[Any]], /,
                   *args: Any, **kwargs: Any) -> Any:
        """Run `fn(*args, **kwargs)` once the limiter allows a send to `chat_id`."""
        return await self._run(chat_id, True, fn, args, kwargs)

    async def edit(self, chat_id: int, fn: Callable[..., Awaitable[Any]], /,
                   *args: Any, **kwargs: Any) -> Any:
        """Like `call`, for edits: only the global limit, so paging doesn't stall a busy group."""
        return await self._run(chat_id, False, fn, args, kwargs)

    async def _run(self, chat_id: int, per_chat: bool, fn, args, kwargs) -> Any:
        for attempt in range(self.max_retries + 1):
            await self.limiter.acquire(chat_id, per_chat=per_chat)
            try:
                return await fn(*args, **kwargs)
            except FloodWait as exc:
                if attempt == self.max_retries:
                    raise
                log.warning("FloodWait %ss on chat %s (attempt %d)", exc.value, chat_id, attempt + 1)
                await asyncio.sleep(exc.value + 1)
