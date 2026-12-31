"""Telegram handlers, grouped by who uses them. Each module exposes register(app, ctx)."""
from __future__ import annotations


def register_all(app, ctx) -> None:
    from bot.handlers import gate
    from bot.handlers.admin import (admin, botsettings, broadcast, cleaning, cleanup, indexing, manage,
                                    posters, texts, updates)
    from bot.handlers.group import chatfilters, settings
    from bot.handlers.user import help, imdb, inline, premium, releases, requests, search, start

    # order matters: within a group the first matching handler wins
    for module in (start, help, search, indexing, admin, settings, requests, updates,
                   cleaning, cleanup, posters, releases, botsettings, gate, premium,
                   chatfilters, texts, imdb, inline, broadcast, manage):
        module.register(app, ctx)
