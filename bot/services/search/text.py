"""Text normalisation shared by the indexer and the query parser."""
from __future__ import annotations

import unicodedata


def normalize(text: str) -> str:
    """Lower-case, strip Latin accents and punctuation, collapse spaces.

    Non-Latin scripts (Devanagari, Tamil, ...) are kept intact.
    """
    out: list[str] = []
    for ch in unicodedata.normalize("NFKD", text or "").lower():
        if unicodedata.category(ch).startswith("M"):
            if out and out[-1].isascii():
                continue  # accent on a Latin letter
            out.append(ch)  # vowel sign in Indic scripts: part of the word
            continue
        out.append(ch if ch.isalnum() else " ")
    return " ".join("".join(out).split())


def tokenize(text: str) -> list[str]:
    """Normalised, de-duplicated tokens in first-seen order."""
    seen: dict[str, None] = {}
    for tok in normalize(text).split():
        seen.setdefault(tok, None)
    return list(seen)
