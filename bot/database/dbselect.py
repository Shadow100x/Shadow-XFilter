"""Pick which MongoDB database receives the next file ."""
from __future__ import annotations

from typing import Sequence


def pick_index(used_bytes: Sequence[int | None], cap_mb: int, margin_pct: int) -> int:
    """First database that is under cap minus margin; else the emptiest one.

    Unknown usage (None) counts as empty so a failed stats call never blocks writes.
    """
    if not used_bytes:
        raise ValueError("no databases configured")
    limit = cap_mb * 1024 * 1024 * (100 - margin_pct) / 100
    usage = [u or 0 for u in used_bytes]
    for i, used in enumerate(usage):
        if used < limit:
            return i
    return min(range(len(usage)), key=usage.__getitem__)
