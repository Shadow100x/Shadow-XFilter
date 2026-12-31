"""All settings come from environment variables (or a .env file). See .env.example."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Mapping

_DEFAULT_PICS = ("https://graph.org/file/56b5deb73f3b132e2bb73.jpg "
                 "https://graph.org/file/5303692652d91d52180c2.jpg "
                 "https://graph.org/file/425b6f46efc7c6d64105f.jpg "
                 "https://graph.org/file/876867e761c6c7a29855b.jpg")
_DEFAULT_PICS_URL = "https://api.aniwallpaper.workers.dev/random?type=girl"

_TRUE = {"1", "true", "yes", "on", "y"}
_FALSE = {"0", "false", "no", "off", "n"}
_SPLIT = re.compile(r"[,\s]+")
MAX_DATABASES = 10


class ConfigError(RuntimeError):
    """Raised when required settings are missing or invalid."""


@dataclass(frozen=True)
class Config:
    api_id: int
    api_hash: str
    bot_token: str
    admin_ids: tuple[int, ...]
    log_channel: int
    database_uris: tuple[str, ...]
    database_name: str = "Shadow-XFilter"
    channels: tuple[int, ...] = ()
    db_size_cap_mb: int = 512
    db_size_margin_pct: int = 10
    session_name: str = "Shadow-XFilter"
    session_in_memory: bool = True
    auto_delete_seconds: int = 300
    pm_search: bool = True
    pm_auto_delete: bool = True
    button_mode: bool = False      # True: one combined button per file
    link_results: bool = False     # True: hyperlink list instead of buttons
    index_caption: bool = True
    max_results: int = 10
    title_index_limit: int = 100_000
    protect_content: bool = False
    bin_channel: int = 0                       # "request fulfilled" reports
    request_channel: int = 0                   # new user requests (falls back to BIN_CHANNEL)
    update_routes: tuple[tuple[int, tuple[int, ...]], ...] = ()
    update_cooldown_hours: int = 72        # a post keeps being edited this long
    update_quiet_seconds: int = 4
    tmdb_api_key: str = ""
    tmdb_language: str = "en-US"
    tmdb_region: str = "IN"
    landscape_poster: bool = True
    default_poster: str = ""
    request_ttl_days: int = 30
    extra_bad_words: tuple[str, ...] = ()
    learn_bad_words: bool = True
    learn_min_files: int = 25
    learn_min_titles: int = 10
    colored_buttons: bool = True
    dedupe_old_files: bool = True         # a re-upload replaces the older identical file
    timezone: str = "Asia/Kolkata"
    digest_hour: int = 18
    digest_weekday: int = 6               # 0=Monday ... 6=Sunday
    digest_month_day: int = 1
    digest_default: str = "weekly"        # off | daily | weekly | monthly
    latest_default: str = "off"           # the same choices, for the latest-uploads post
    release_default: str = "off"          # and for the new-releases post
    top_poster: bool = True
    top_cooldown_seconds: int = 60
    maintenance: bool = False
    record_requests: bool = True
    notify_requests: bool = True
    release_regions: tuple[str, ...] = ("IN", "US", "KR", "JP", "GB")
    release_languages: tuple[str, ...] = ("hi", "ta", "te", "ml", "kn", "en", "ko", "ja")
    releases_cooldown_seconds: int = 30
    # access control
    fsub: bool = False
    fsub_auto_approve: bool = False
    fsub_channels: tuple[int, ...] = ()
    verification: bool = False
    shortener_site: str = ""
    shortener_api: str = ""
    tutorial_url: str = ""
    verify_stages: int = 1
    verify_gap_hours: tuple[float, ...] = (12.0,)
    verify_min_seconds: int = 15
    verify_link_minutes: int = 60
    # premium
    premium: bool = False
    premium_upi: bool = True
    premium_stars: bool = True
    referrals: bool = True
    redeem_codes: bool = True
    expiry_reminders: bool = True
    premium_plans: tuple[tuple[int, int, int], ...] = ((7, 29, 25), (30, 99, 80), (90, 249, 200), (365, 799, 650))
    upi_id: str = ""
    upi_qr: str = ""
    premium_log_channel: int = 0
    referral_target: int = 10
    referral_reward_days: int = 7
    reminder_days: tuple[int, ...] = (3, 1)
    omdb_api_key: str = ""
    public_url: str = ""
    stream_link_hours: int = 6
    stream_max_concurrent: int = 5
    send_all: bool = True
    filters_on: bool = True
    imdb: bool = True
    inline_search: bool = True
    stream: bool = False
    download: bool = False
    imdb_plot_mode: str = "card"          # card | telegraph
    port: int = 8080
    welcome_text: str = ""                       # empty = Script.START_TXT
    pics: tuple[str, ...] = ()                  # random images for Start / Help / About
    updates_url: str = "https://t.me/CineVerseUpdates10x"
    support_url: str = "https://t.me/CineVerseSupport"
    owner_name: str = "𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬 👑"
    instagram_url: str = "https://www.instagram.com/cinephilesverse?knvt=MTkydG5pNnBmdzkzZA=="
    youtube_url: str = "https://youtube.com/@cinephilesverse?si=Pga1LI9uTRyGsEFI"
    multi_tokens: tuple[str, ...] = ()           # extra bots that share the streaming load
    rich_messages: bool = True                   # table-style help and settings screens
    owner_url: str = "https://t.me/LordShadow10x"  # "Contact Admin" link
    group_url: str = "https://t.me/CineVerseSearch"                          # your movie group (PM search disabled)
    file_caption: str = ""                       # empty = Script.CAPTION
    log_level: str = "INFO"
    pics_url: tuple[str, ...] = ()               # random-image links, preferred over `pics`
    source_url: str = "https://github.com/Shadow100x/Shadow-XFilter"
    result_font: str = "smallcaps"
    verify_log_channel: int = 0
    auto_post_requests: bool = True              # post every missed search to the request channel


def load_env_file(path: str = ".env") -> None:
    """Read KEY=value lines from `.env`; variables already set by the host win."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            lines = handle.read().splitlines()
    except FileNotFoundError:
        return
    for line in lines:
        key, sep, value = line.strip().partition("=")
        if sep and not key.startswith("#"):
            value = value.strip()
            if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            os.environ.setdefault(key.strip(), value)


def load_config(env: Mapping[str, str] | None = None) -> Config:
    """Build a Config from environment variables; report every problem at once."""
    if env is None:
        load_env_file()
        env = os.environ
    errors: list[str] = []

    def text(key: str, default: str = "") -> str:
        value = env.get(key)
        return value.strip() if value is not None and value.strip() else default

    def number(key: str, default: int | None, lo: int | None = None,
               hi: int | None = None) -> int:
        raw = text(key)
        if not raw:
            if default is None:
                errors.append(f"{key} is required")
                return 0
            return default
        try:
            value = int(raw)
        except ValueError:
            errors.append(f"{key} must be an integer (got {raw!r})")
            return default or 0
        if (lo is not None and value < lo) or (hi is not None and value > hi):
            errors.append(f"{key} must be between {lo} and {hi} (got {value})")
        return value

    def flag(key: str, default: bool) -> bool:
        raw = text(key).lower()
        if not raw:
            return default
        if raw in _TRUE:
            return True
        if raw in _FALSE:
            return False
        errors.append(f"{key} must be true or false (got {raw!r})")
        return default

    def ids(key: str, required: bool = False) -> tuple[int, ...]:
        raw = text(key)
        if not raw:
            if required:
                errors.append(f"{key} is required")
            return ()
        out = []
        for part in _SPLIT.split(raw):
            if not part:
                continue
            try:
                out.append(int(part))
            except ValueError:
                errors.append(f"{key} has a non-numeric id: {part!r}")
        return tuple(out)

    def routes(key: str) -> tuple[tuple[int, tuple[int, ...]], ...]:
        """UPDATE_ROUTES="-1001:-1005;-1002:-1006,-1007" (index channel : update channels)."""
        raw = text(key)
        out = []
        for entry in re.split(r"[;\n]+", raw):
            entry = entry.strip()
            if not entry:
                continue
            try:
                src, targets = entry.split(":", 1)
                out.append((int(src), tuple(int(t) for t in _SPLIT.split(targets.strip()) if t)))
            except ValueError:
                errors.append(f"{key} entry {entry!r} must look like -1001:-1005,-1006")
        return tuple(out)

    plans: list[tuple[int, int, int]] = []
    for entry in _SPLIT.split(text("PREMIUM_PLANS", "7:29:25,30:99:80,90:249:200,365:799:650")):
        if not entry:
            continue
        try:
            days, inr, stars = (int(x) for x in entry.split(":"))
            if days < 1 or inr < 0 or stars < 0 or (inr == 0 and stars == 0):
                raise ValueError
            plans.append((days, inr, stars))
        except ValueError:
            errors.append(f"PREMIUM_PLANS entry {entry!r} must look like days:rupees:stars (e.g. 30:99:80)")
    gaps: list[float] = []
    for part in _SPLIT.split(text("VERIFY_GAP_HOURS", "12")):
        if part:
            try:
                gaps.append(float(part))
            except ValueError:
                errors.append(f"VERIFY_GAP_HOURS has a non-numeric value: {part!r}")
    plot_mode = text("IMDB_PLOT_MODE", "card").lower()
    if plot_mode not in ("card", "telegraph"):
        errors.append("IMDB_PLOT_MODE must be card or telegraph")
    koyeb = text("KOYEB_PUBLIC_DOMAIN")
    public_url = (text("PUBLIC_URL") or text("RENDER_EXTERNAL_URL")
                  or (f"https://{koyeb}" if koyeb else "")).rstrip("/")
    tz_name = text("TIMEZONE", "Asia/Kolkata")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(tz_name)
    except Exception:  # unknown name or missing tz database
        errors.append(f"TIMEZONE {tz_name!r} is not a valid IANA zone (e.g. Asia/Kolkata)")
    digest_default = text("DIGEST_DEFAULT", "weekly").lower()
    if digest_default not in ("off", "daily", "weekly", "monthly"):
        errors.append("DIGEST_DEFAULT must be off, daily, weekly or monthly")

    api_hash = text("API_HASH")
    if not api_hash:
        errors.append("API_HASH is required")
    bot_token = text("BOT_TOKEN")
    if not bot_token:
        errors.append("BOT_TOKEN is required")

    uris = []
    primary = text("DATABASE_URI")
    if primary:
        uris.append(primary)
    else:
        errors.append("DATABASE_URI is required")
    for n in range(2, MAX_DATABASES + 1):             # DATABASE_URI2 ... DATABASE_URI10, all optional
        extra = text(f"DATABASE_URI{n}")
        if extra and extra not in uris:               # the same URI twice would count files twice
            uris.append(extra)

    cfg = Config(
        api_id=number("API_ID", None),
        api_hash=api_hash,
        bot_token=bot_token,
        admin_ids=ids("ADMINS", required=True),
        log_channel=number("LOG_CHANNEL", None),
        database_uris=tuple(uris),
        database_name=text("DATABASE_NAME", "Shadow-XFilter"),
        channels=ids("CHANNELS"),
        db_size_cap_mb=number("DB_SIZE_CAP_MB", 512, 1),
        db_size_margin_pct=number("DB_SIZE_MARGIN_PCT", 10, 0, 50),
        session_name=text("SESSION_NAME", "Shadow-XFilter"),
        session_in_memory=flag("SESSION_IN_MEMORY", True),
        auto_delete_seconds=number("AUTO_DELETE_SECONDS", 300, 0),
        pm_search=flag("PM_SEARCH", True),
        pm_auto_delete=flag("PM_AUTO_DELETE", True),
        button_mode=flag("BUTTON_MODE", False),
        link_results=flag("LINK_RESULTS", False),
        index_caption=flag("INDEX_CAPTION", True),
        max_results=number("MAX_RESULTS", 10, 1, 30),
        title_index_limit=number("TITLE_INDEX_LIMIT", 100_000, 1000),
        protect_content=flag("PROTECT_CONTENT", False),
        bin_channel=number("BIN_CHANNEL", 0),
        request_channel=number("REQUEST_CHANNEL", 0),
        update_routes=routes("UPDATE_ROUTES"),
        update_cooldown_hours=number("UPDATE_COOLDOWN_HOURS", 72, 0),
        update_quiet_seconds=number("UPDATE_QUIET_SECONDS", 4, 1),
        tmdb_api_key=text("TMDB_API_KEY"),
        tmdb_language=text("TMDB_LANGUAGE", "en-US"),
        tmdb_region=text("TMDB_REGION", "IN").upper(),
        landscape_poster=flag("LANDSCAPE_POSTER", True),
        default_poster=text("DEFAULT_POSTER"),
        request_ttl_days=number("REQUEST_TTL_DAYS", 30, 1),
        extra_bad_words=tuple(w for w in _SPLIT.split(text("EXTRA_BAD_WORDS")) if w),
        learn_bad_words=flag("LEARN_BAD_WORDS", True),
        learn_min_files=number("LEARN_MIN_FILES", 25, 2),
        learn_min_titles=number("LEARN_MIN_TITLES", 10, 1),
        colored_buttons=flag("COLORED_BUTTONS", True),
        dedupe_old_files=flag("DEDUPE_OLD_FILES", True),
        timezone=tz_name,
        digest_hour=number("DIGEST_HOUR", 18, 0, 23),
        digest_weekday=number("DIGEST_WEEKDAY", 6, 0, 6),
        digest_month_day=number("DIGEST_MONTH_DAY", 1, 1, 28),
        digest_default=digest_default,
        top_poster=flag("TOP_POSTER", True),
        top_cooldown_seconds=number("TOP_COOLDOWN_SECONDS", 60, 0),
        maintenance=flag("MAINTENANCE_MODE", False),
        record_requests=flag("RECORD_REQUESTS", True),
        notify_requests=flag("NOTIFY_REQUESTS", True),
        release_regions=tuple(x.upper() for x in _SPLIT.split(text("RELEASE_REGIONS", "IN,US,KR,JP,GB")) if x),
        release_languages=tuple(x.lower() for x in _SPLIT.split(
            text("RELEASE_LANGUAGES", "hi,ta,te,ml,kn,en,ko,ja")) if x),
        releases_cooldown_seconds=number("RELEASES_COOLDOWN_SECONDS", 30, 0),
        fsub=flag("FORCE_SUBSCRIBE", bool(text("FSUB_CHANNELS"))),
        fsub_auto_approve=flag("FSUB_AUTO_APPROVE", False),
        fsub_channels=ids("FSUB_CHANNELS"),
        verification=flag("VERIFICATION", bool(text("SHORTENER_SITE") and text("SHORTENER_API"))),
        shortener_site=text("SHORTENER_SITE").replace("https://", "").replace("http://", "").strip("/"),
        shortener_api=text("SHORTENER_API"),
        tutorial_url=text("TUTORIAL_URL"),
        verify_stages=number("VERIFY_STAGES", 1, 1, 3),
        verify_gap_hours=tuple(gaps) or (12.0,),
        verify_min_seconds=number("VERIFY_MIN_SECONDS", 15, 0),
        verify_link_minutes=number("VERIFY_LINK_MINUTES", 60, 1),
        premium=flag("PREMIUM", False),
        premium_upi=flag("PREMIUM_UPI", True),
        premium_stars=flag("PREMIUM_STARS", True),
        referrals=flag("REFERRALS", True),
        redeem_codes=flag("REDEEM_CODES", True),
        expiry_reminders=flag("EXPIRY_REMINDERS", True),
        premium_plans=tuple(plans),
        upi_id=text("UPI_ID"),
        upi_qr=text("UPI_QR"),
        premium_log_channel=number("PREMIUM_LOG_CHANNEL", 0),
        referral_target=number("REFERRAL_TARGET", 10, 1),
        referral_reward_days=number("REFERRAL_REWARD_DAYS", 7, 1),
        reminder_days=tuple(sorted({int(x) for x in _SPLIT.split(text("REMINDER_DAYS", "3,1")) if x.isdigit() and int(x) > 0}, reverse=True)),
        omdb_api_key=text("OMDB_API_KEY"),
        public_url=public_url,
        stream_link_hours=number("STREAM_LINK_HOURS", 6, 1),
        stream_max_concurrent=number("STREAM_MAX_CONCURRENT", 5, 1),
        send_all=flag("SEND_ALL", True),
        filters_on=flag("CHAT_FILTERS", True),
        imdb=flag("IMDB_COMMAND", True),
        inline_search=flag("INLINE_SEARCH", True),
        stream=flag("STREAM_LINKS", False),
        download=flag("DOWNLOAD_LINKS", False),
        imdb_plot_mode=plot_mode,
        port=number("PORT", 8080, 1, 65535),
        welcome_text=text("WELCOME_TEXT").replace("\\n", "\n"),
        pics=tuple(text("PICS", _DEFAULT_PICS).split()),
        updates_url=text("UPDATES_URL", Config.updates_url),
        owner_name=text("OWNER_NAME", Config.owner_name),
        instagram_url=text("INSTAGRAM_URL", Config.instagram_url),
        youtube_url=text("YOUTUBE_URL", Config.youtube_url),
        multi_tokens=tuple(env[k].strip() for k in sorted(
            (k for k in env if re.fullmatch(r"MULTI_TOKEN\d*", k)), key=lambda k: int(k[11:] or 0))
            if env[k].strip()),
        rich_messages=flag("RICH_MESSAGES", True),
        support_url=text("SUPPORT_URL", Config.support_url),
        owner_url=text("OWNER_URL", Config.owner_url),
        group_url=text("GROUP_URL", Config.group_url),
        file_caption=text("FILE_CAPTION").replace("\\n", "\n"),
        log_level=text("LOG_LEVEL", "INFO").upper(),
        pics_url=tuple(u for u in text("PICS_URL", _DEFAULT_PICS_URL).split()
                       if u.lower() not in ("none", "off")),
        source_url=text("SOURCE_URL", Config.source_url),
        result_font=text("RESULT_FONT", "smallcaps").lower(),
        verify_log_channel=number("VERIFY_LOG_CHANNEL", 0),
        auto_post_requests=flag("AUTO_POST_REQUESTS", True),
    )
    if errors:
        raise ConfigError("Invalid configuration:\n - " + "\n - ".join(errors))
    return cfg
