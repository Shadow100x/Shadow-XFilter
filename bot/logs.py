"""Logging setup plus an in-memory ring buffer that /logs reads from."""
from __future__ import annotations

import collections
import logging

_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"


class RingHandler(logging.Handler):
    """Keeps the last N log lines so /logs works even where stdout is hidden."""

    def __init__(self, capacity: int = 2000) -> None:
        super().__init__()
        self.lines: collections.deque[tuple[int, str]] = collections.deque(maxlen=capacity)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.lines.append((record.levelno, self.format(record)))
        except Exception:  # logging must never raise
            pass

    def tail(self, count: int, errors_only: bool = False) -> str:
        rows = [text for level, text in self.lines if not errors_only or level >= logging.WARNING]
        return "\n".join(rows[-count:])


buffer = RingHandler()


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(level=getattr(logging, level, logging.INFO), format=_FORMAT)
    buffer.setFormatter(logging.Formatter(_FORMAT))
    logging.getLogger().addHandler(buffer)
    for noisy in ("pyrogram", "pymongo", "aiohttp"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
