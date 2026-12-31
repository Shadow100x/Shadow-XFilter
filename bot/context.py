"""Shared application state handed to every handler module."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Awaitable, Callable

from bot.config import Config
from bot.database.access import (
    CodesRepo,
    FsubRepo,
    PaymentsRepo,
    PremiumRepo,
    ReferralsRepo,
    VerifyRepo,
)
from bot.database.badwords import BadWordsRepo, PostersRepo
from bot.database.chats import ChatsRepo
from bot.database.filters import FiltersRepo, TextsRepo
from bot.database.files import FilesRepo
from bot.database.misc import ChannelsRepo, FlagsRepo, ScheduleRepo
from bot.database.pool import DbPool
from bot.database.requests import AliasesRepo, LinksRepo, PostedRepo, RequestsRepo, RoutesRepo
from bot.database.users import UsersRepo
from bot.services.core.cache import TTLCache
from bot.services.search.cleaner import Cleaner
from bot.services.core.flags import Flags
from bot.services.media.omdb import Omdb
from bot.services.media.posters import Posters
from bot.services.media.posttext import UpdateBatcher
from bot.services.chat.scheduler import DeleteScheduler
from bot.services.chat.sender import Sender
from bot.services.core.shortener import Shortener
from bot.services.search.suggest import TitleIndex
from bot.services.media.telegraph import Telegraph
from bot.services.media.tmdb import Tmdb

# async hook(message, query_text, tokens) called after a search finds nothing
FailedSearchHook = Callable[..., Awaitable[None]]


@dataclass
class AppContext:
    cfg: Config
    pool: DbPool
    files: FilesRepo
    users: UsersRepo
    chats: ChatsRepo
    channels: ChannelsRepo
    schedule: ScheduleRepo
    requests: RequestsRepo
    aliases_repo: AliasesRepo
    links: LinksRepo
    routes_repo: RoutesRepo
    posted: PostedRepo
    badwords: BadWordsRepo
    posters_repo: PostersRepo
    sender: Sender
    scheduler: DeleteScheduler
    titles: TitleIndex
    cleaner: Cleaner
    tmdb: Tmdb
    posters: Posters
    batcher: UpdateBatcher
    flags: Flags
    flags_repo: FlagsRepo
    premium: PremiumRepo
    verify: VerifyRepo
    codes: CodesRepo
    payments: PaymentsRepo
    referrals: ReferralsRepo
    fsub_repo: FsubRepo
    shortener: Shortener
    filters_repo: FiltersRepo
    texts_repo: TextsRepo
    omdb: Omdb
    telegraph: Telegraph
    searches: TTLCache = field(default_factory=lambda: TTLCache(maxsize=2000, ttl=3600))
    banned: set[int] = field(default_factory=set)
    approved: set[int] = field(default_factory=set)
    channel_ids: set[int] = field(default_factory=set)
    aliases: dict[str, list[str]] = field(default_factory=dict)
    db_routes: dict[int, list[int]] = field(default_factory=dict)
    bot_username: str = ""
    bot_name: str = ""
    started_at: float = field(default_factory=time.time)
    failed_search_hooks: list[FailedSearchHook] = field(default_factory=list)
    index_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    index_cancel: asyncio.Event = field(default_factory=asyncio.Event)
    # filled in by handler modules / main
    title_results: Callable[..., Awaitable[None]] | None = None
    announce_bad_word: Callable[[dict], Awaitable[None]] | None = None
    reclean: Callable[..., Awaitable[tuple[int, int]]] | None = None
    texts: dict = field(default_factory=dict)
    try_filter: Callable[..., Awaitable[bool]] | None = None
    gate: Callable[..., Awaitable[bool]] | None = None
    fsub_load: Callable[..., Awaitable[None]] | None = None
    alert: Callable[..., Awaitable[None]] | None = None
    verify_start: Callable[..., Awaitable[None]] | None = None
    on_referral: Callable[..., Awaitable[None]] | None = None
    record_request: Callable[..., Awaitable[None]] | None = None
    notifier: object | None = None
    top_lists: object | None = None

    def is_admin(self, user_id: int | None) -> bool:
        return user_id is not None and user_id in self.cfg.admin_ids

    def routes_for(self, source: int) -> list[int]:
        """Update channels for an index channel (env routes + admin-added routes)."""
        targets = [t for src, ts in self.cfg.update_routes if src == source for t in ts]
        targets += self.db_routes.get(source, [])
        return list(dict.fromkeys(targets))
