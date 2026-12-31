"""Entry point: `python -m bot`."""
from __future__ import annotations

import asyncio
import contextlib
import logging
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from pyrogram import Client, idle
from pyrogram.errors import FloodWait

from bot.services.chat import replies
from bot.config import ConfigError, load_config
from bot.context import AppContext
from bot.services.chat import ui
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
from bot.handlers import register_all
from bot.handlers.user import top as top_handlers
from bot.handlers.user.premium import PremiumWatcher
from bot.handlers.user.requests import RequestNotifier
from bot.handlers.admin.updates import UpdatePoster
from bot.logs import setup_logging
from bot.services.search.cleaner import Cleaner
from bot.services.core.flags import Flags
from bot.services.media.omdb import Omdb
from bot.services.media.posters import Posters
from bot.services.media.posttext import UpdateBatcher
from bot.services.search.query import parse_query
from bot.services.chat.scheduler import DeleteScheduler
from bot.services.chat.sender import Sender
from bot.services.core.shortener import Shortener
from bot.services.search.suggest import TitleIndex
from bot.services.media.telegraph import Telegraph
from bot.services.media.tmdb import Tmdb
from bot.web.server import start_web
from bot.web.stream import StreamService
from bot.Script import script

log = logging.getLogger("bot")
_WORKERS = 60                  # how many messages are handled at once


async def _start_client(client: Client) -> None:
    for attempt in range(3):
        try:
            await client.start()
            return
        except FloodWait as exc:
            log.warning("FloodWait on start: sleeping %ss", exc.value)
            await asyncio.sleep(exc.value + 1)
    await client.start()


async def _start_helpers(cfg) -> list[Client]:
    """Extra bots from MULTI_TOKEN* that only serve streams and downloads."""
    async def start(number: int, token: str):
        helper = Client(f"helper{number}", api_id=cfg.api_id, api_hash=cfg.api_hash, bot_token=token,
                        in_memory=True, no_updates=True, sleep_threshold=60,
                        max_concurrent_transmissions=cfg.stream_max_concurrent)
        try:
            await helper.start()
        except Exception as exc:  # a bad token must not stop the bot
            log.warning("MULTI_TOKEN bot %d did not start: %s", number, type(exc).__name__)
            return None
        return helper

    started = await asyncio.gather(*(start(n, t) for n, t in enumerate(cfg.multi_tokens, 1)))
    return [c for c in started if c is not None]


async def _housekeeping(ctx: AppContext) -> None:
    """Slow periodic chores: expire old unfulfilled requests."""
    while True:
        try:
            expired = await ctx.requests.expire(ctx.cfg.request_ttl_days)
            if expired:
                log.info("expired %d old requests", expired)
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("housekeeping failed")
        await asyncio.sleep(6 * 3600)


async def amain() -> None:
    cfg = load_config()
    setup_logging(cfg.log_level)

    pool = DbPool(cfg.database_uris, cfg.database_name, cfg.db_size_cap_mb, cfg.db_size_margin_pct)
    await pool.start()
    if len(pool.dbs) > 1:
        log.info("Multiple database mode: %d databases", len(pool.dbs))

    files = FilesRepo(pool)
    users = UsersRepo(pool.primary)
    flags_repo = FlagsRepo(pool.primary)
    flags = Flags(cfg, await flags_repo.load())
    chats = ChatsRepo(pool.primary, {
        "auto_filter": True, "auto_delete": cfg.auto_delete_seconds,
        "button_mode": flags.button_mode, "link_results": flags.link_results,
        "digest": flags.digest_default, "latest_digest": flags.latest_default,
        "release_digest": flags.release_default, "top_poster": flags.top_poster,
        "font": flags.result_font})
    channels = ChannelsRepo(pool.primary)
    schedule = ScheduleRepo(pool.primary)

    client = Client(cfg.session_name, api_id=cfg.api_id, api_hash=cfg.api_hash,
                    bot_token=cfg.bot_token, in_memory=cfg.session_in_memory,
                    sleep_threshold=60, workers=_WORKERS,
                    # without this the library downloads one file at a time, so streams queue up
                    max_concurrent_transmissions=cfg.stream_max_concurrent)
    sender = Sender()
    scheduler = DeleteScheduler(
        schedule, lambda chat_id, ids: sender.call(chat_id, client.delete_messages, chat_id, ids))
    ui.configure(flags.colored_buttons)

    aliases_repo = AliasesRepo(pool.primary)

    async def load_titles() -> list[tuple[str, str]]:
        rows = await files.all_titles(cfg.title_index_limit)
        # alias spellings also feed "did you mean", pointing at the real title
        rows += [(r["_id"], r["title"]) for r in await aliases_repo.all()]
        return rows

    titles = TitleIndex(load_titles)
    badwords = BadWordsRepo(pool.primary)
    approved_words, rejected_words = await badwords.load()
    cleaner = Cleaner(extra=set(cfg.extra_bad_words) | approved_words, keep=rejected_words)
    posters_repo = PostersRepo(pool.primary)
    tmdb = Tmdb(cfg.tmdb_api_key, cfg.tmdb_language, cfg.tmdb_region, pool.primary.tmdb_cache)

    ctx = AppContext(
        cfg=cfg, pool=pool, files=files, users=users, chats=chats, channels=channels,
        schedule=schedule, requests=RequestsRepo(pool.primary), aliases_repo=aliases_repo,
        links=LinksRepo(pool.primary), routes_repo=RoutesRepo(pool.primary),
        posted=PostedRepo(pool.primary), badwords=badwords, posters_repo=posters_repo,
        sender=sender, scheduler=scheduler, titles=titles, cleaner=cleaner, tmdb=tmdb,
        posters=Posters(posters_repo, cfg.default_poster, flags.landscape_poster, tmdb),
        batcher=UpdateBatcher(quiet=cfg.update_quiet_seconds), flags=flags, flags_repo=flags_repo,
        premium=PremiumRepo(pool.primary), verify=VerifyRepo(pool.primary),
        codes=CodesRepo(pool.primary), payments=PaymentsRepo(pool.primary),
        referrals=ReferralsRepo(pool.primary), fsub_repo=FsubRepo(pool.primary),
        shortener=Shortener(cfg.shortener_site, cfg.shortener_api),
        filters_repo=FiltersRepo(pool.primary), texts_repo=TextsRepo(pool.primary),
        omdb=Omdb(cfg.omdb_api_key, pool.primary.tmdb_cache),
        telegraph=Telegraph(pool.primary.settings, pool.primary.tmdb_cache))
    ctx.banned = await users.banned_ids()
    ctx.approved = await chats.load_approved()
    ctx.channel_ids = set(cfg.channels) | {c["_id"] for c in await channels.all()}
    ctx.aliases = {r["_id"]: parse_query(r["title"]) for r in await aliases_repo.all()}
    ctx.db_routes = await ctx.routes_repo.all()
    ctx.texts = await ctx.texts_repo.load()
    ctx.notifier = RequestNotifier(ctx, client)
    poster = UpdatePoster(ctx, client)
    watcher = PremiumWatcher(ctx, client)
    top_lists = top_handlers.TopLists(ctx, client)
    ctx.top_lists = top_lists
    digest = top_handlers.DigestPoster(ctx, top_lists)

    replies.install(client, ctx)
    register_all(client, ctx)
    top_handlers.register(client, ctx, top_lists)
    await ctx.fsub_load()
    await _start_client(client)
    me = await client.get_me()
    ctx.bot_username = me.username
    ctx.bot_name = me.first_name or me.username
    log.info(script.LOGO)
    helpers = await _start_helpers(cfg)
    if helpers:
        log.info("%d helper bot(s) share the streaming load", len(helpers))
    runner = await start_web(cfg.port, ctx.started_at, StreamService(ctx, client, helpers).routes())
    if (flags.stream or flags.download) and not cfg.public_url:
        log.warning("Stream/download links are on but PUBLIC_URL is not set, so no links are shown")
    background = [asyncio.create_task(c) for c in (
        scheduler.run(), ctx.notifier.run(), poster.run(), digest.run(), watcher.run(), _housekeeping(ctx))]
    log.info("@%s is up (%d approved groups, %d channels)",
             me.username, len(ctx.approved), len(ctx.channel_ids))
    try:
        now = datetime.now(ZoneInfo(cfg.timezone))
        await sender.call(cfg.log_channel, client.send_message, cfg.log_channel,
                          script.RESTART_TXT.format(bot=me.mention, date=now.date(),
                                                    time=now.strftime("%I:%M:%S %p"), timezone=cfg.timezone))
    except Exception as exc:
        log.warning("could not write to LOG_CHANNEL: %r", exc)

    try:
        await idle()
    finally:
        for task in background:
            task.cancel()
        for task in background:
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await tmdb.close()
        await ctx.shortener.close()
        await ctx.omdb.close()
        await ctx.telegraph.close()
        await runner.cleanup()
        for bot_client in (client, *helpers):
            await bot_client.stop()
        await pool.close()


def main() -> None:
    try:
        import uvloop
        uvloop.install()
    except ImportError:
        pass
    try:
        asyncio.run(amain())
    except ConfigError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(2)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
