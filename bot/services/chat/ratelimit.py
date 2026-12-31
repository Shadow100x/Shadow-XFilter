"""Outgoing-message limiter that stays inside Telegram's documented limits.

* private chat: one message per second on average, short bursts of up to 3 allowed
* group/channel: at most 20 messages per minute
* whole bot: at most ~25 messages per second (limit is about 30)
"""
from __future__ import annotations

import asyncio
import time
from collections import defaultdict, deque
from typing import Callable


class RateLimiter:
    def __init__(self, global_per_sec: int = 25, private_gap: float = 1.0,
                 group_per_min: int = 20, private_burst: int = 3,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.global_per_sec = global_per_sec
        self.private_gap = private_gap
        self.group_per_min = group_per_min
        self.private_burst = private_burst
        self._clock = clock
        self._global: deque[float] = deque()
        self._private: dict[int, deque[float]] = {}
        self._hist: dict[int, deque[float]] = defaultdict(deque)

    def reserve(self, chat_id: int, now: float | None = None, *, per_chat: bool = True) -> float:
        """Return 0 and record the send if allowed, else seconds to wait."""
        now = self._clock() if now is None else now
        g = self._global
        while g and now - g[0] >= 1.0:
            g.popleft()
        wait = 0.0
        if len(g) >= self.global_per_sec:
            wait = max(wait, 1.0 - (now - g[0]))
        if not per_chat:
            pass
        elif chat_id > 0:
            window = self.private_gap * self.private_burst
            sent = self._private.setdefault(chat_id, deque())
            while sent and now - sent[0] >= window:
                sent.popleft()
            if len(sent) >= self.private_burst:
                wait = max(wait, window - (now - sent[0]))
        else:
            h = self._hist[chat_id]
            while h and now - h[0] >= 60.0:
                h.popleft()
            if len(h) >= self.group_per_min:
                wait = max(wait, 60.0 - (now - h[0]))
        if wait > 0:
            return wait
        g.append(now)
        if per_chat:
            if chat_id > 0:
                self._private[chat_id].append(now)
            else:
                self._hist[chat_id].append(now)
            self._gc(now)
        return 0.0

    def _gc(self, now: float) -> None:
        if len(self._private) > 10_000:
            self._private = {k: v for k, v in self._private.items() if v and now - v[-1] < 60}
        if len(self._hist) > 10_000:
            self._hist = defaultdict(
                deque, {k: v for k, v in self._hist.items() if v and now - v[-1] < 60})

    async def acquire(self, chat_id: int, *, per_chat: bool = True) -> None:
        while True:
            wait = self.reserve(chat_id, per_chat=per_chat)
            if wait <= 0:
                return
            await asyncio.sleep(min(wait, 5.0) + 0.01)
