"""Text for the /imdb card and its Telegraph page."""
from __future__ import annotations

import html

from bot.Script import script
from bot.services.chat.format import truncate


def build_card(d: dict, omdb: dict | None, plot_chars: int, max_len: int) -> str:
    """Card text that always fits `max_len` (1024 for photo captions)."""
    head = script.IMDB_TITLE.format(title=html.escape(d["title"]) + (f" ({d['year']})" if d["year"] else ""))
    if d.get("tagline"):
        head += f"\n<i>{html.escape(truncate(d['tagline'], 90))}</i>"
    ratings = []
    if omdb and omdb.get("rating"):
        votes = f" ({omdb['votes']} votes)" if omdb.get("votes") else ""
        ratings.append(f"IMDb {omdb['rating']}/10{votes}")
    if d.get("rating"):
        ratings.append(f"TMDB {d['rating']}/10")
    facts = []

    def add(template: str, value: str) -> None:
        if value:
            facts.append(template.format(value=html.escape(value)))

    add(script.IMDB_RATING, " · ".join(ratings))
    add(script.IMDB_GENRE, ", ".join(d["genres"][:4]))
    add(script.IMDB_RUNTIME, str(d.get("runtime") or ""))
    add(script.IMDB_RATED, (omdb or {}).get("rated") or "")
    add(script.IMDB_AUDIO, ", ".join(x for x in d.get("languages", []) if x))
    if d.get("kind") == "tv" and d.get("seasons"):
        facts.append(script.IMDB_SEASONS.format(seasons=d["seasons"], episodes=d.get("episodes") or "?"))
    if d.get("makers"):
        add(script.IMDB_DIRECTOR if d["maker_label"] == "Director" else script.IMDB_CREATOR,
            ", ".join(d["makers"]))
    add(script.IMDB_CAST, ", ".join(d.get("cast") or []))
    if omdb and omdb.get("awards"):
        facts.append(f"🏆 {html.escape(truncate(omdb['awards'], 80))}")
    base = head + "\n\n" + "\n".join(facts)
    plot = d.get("overview") or ""
    if not plot:
        return base[:max_len]
    budget = max_len - len(base) - 12
    if budget < 60:
        return base[:max_len]
    return f"{base}\n\n📖 {html.escape(truncate(plot, min(plot_chars, budget)))}"


def telegraph_nodes(d: dict, omdb: dict | None) -> list[dict]:
    """Telegraph content: poster, facts, full plot."""
    nodes: list[dict] = []
    if d.get("poster"):
        nodes.append({"tag": "img", "attrs": {"src": d["poster"]}})
    facts = [f"{d['title']} ({d['year']})" if d["year"] else d["title"]]
    if omdb and omdb.get("rating"):
        facts.append(f"IMDb: {omdb['rating']}/10")
    if d.get("rating"):
        facts.append(f"TMDB: {d['rating']}/10")
    if d["genres"]:
        facts.append("Genres: " + ", ".join(d["genres"]))
    if d.get("makers"):
        facts.append(f"{d['maker_label']}: " + ", ".join(d["makers"]))
    if d.get("cast"):
        facts.append("Cast: " + ", ".join(d["cast"]))
    nodes += [{"tag": "p", "children": [line]} for line in facts]
    if d.get("overview"):
        nodes += [{"tag": "h4", "children": ["Plot"]}, {"tag": "p", "children": [d["overview"]]}]
    return nodes
