"""Small in-memory cache with TTL and a size bound (keeps RAM flat)."""
from __future__ import annotations

import secrets
import time
from collections import OrderedDict
from typing import Any, Callable


class TTLCache:
    def __init__(self, maxsize: int = 2000, ttl: float = 3600.0,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.maxsize = maxsize
        self.ttl = ttl
        self._clock = clock
        self._data: OrderedDict[str, tuple[float, Any]] = OrderedDict()

    def _purge(self) -> None:
        now = self._clock()
        while self._data:
            key, (expires, _) = next(iter(self._data.items()))
            if expires > now:
                break
            del self._data[key]

    def put(self, value: Any) -> str:
        self._purge()
        while len(self._data) >= self.maxsize:
            self._data.popitem(last=False)
        key = secrets.token_urlsafe(5)
        while key in self._data:
            key = secrets.token_urlsafe(5)
        self._data[key] = (self._clock() + self.ttl, value)
        return key

    def get(self, key: str) -> Any | None:
        item = self._data.get(key)
        if item is None:
            return None
        if item[0] <= self._clock():
            del self._data[key]
            return None
        return item[1]

    def __len__(self) -> int:
        return len(self._data)
