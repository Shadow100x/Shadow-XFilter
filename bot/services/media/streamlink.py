"""Signed, expiring stream/download tokens and HTTP Range parsing ."""
from __future__ import annotations

import base64
import hashlib
import hmac
import time


def _key(secret: str) -> bytes:
    return hashlib.sha256(f"stream:{secret}".encode()).digest()


def make_token(secret: str, unique_id: str, expires_at: int) -> str:
    sig = hmac.new(_key(secret), f"{unique_id}|{expires_at}".encode(), hashlib.sha256).digest()[:16]
    return f"{unique_id}.{expires_at}.{base64.urlsafe_b64encode(sig).decode().rstrip('=')}"


def verify_token(secret: str, token: str, now: float | None = None) -> str | None:
    """The file's unique id if the token is genuine and not expired."""
    parts = token.split(".")
    if len(parts) != 3 or not parts[1].isdigit():
        return None
    unique_id, expires, _ = parts
    if int(expires) < (time.time() if now is None else now):
        return None
    expected = make_token(secret, unique_id, int(expires))
    return unique_id if hmac.compare_digest(expected, token) else None


def parse_range(header: str | None, size: int) -> tuple[int, int] | None | str:
    """(start, end) inclusive; None if no Range header; "invalid" if unsatisfiable."""
    if not header:
        return None
    if not header.startswith("bytes=") or "," in header:
        return "invalid"
    start_s, _, end_s = header[6:].partition("-")
    try:
        if start_s == "":                                  # suffix: last N bytes
            n = int(end_s)
            start, end = max(size - n, 0), size - 1
        else:
            start = int(start_s)
            end = int(end_s) if end_s else size - 1
    except ValueError:
        return "invalid"
    end = min(end, size - 1)
    return "invalid" if start < 0 or start > end or size == 0 else (start, end)
