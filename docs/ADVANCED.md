# Advanced settings

You don't need any of these to run the bot. To change one, add `NAME=value` on its own line in `.env`, or add it in your host's settings. Several can also be changed live with `/botsettings`, and a change made there wins over the value here.

## Database

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `DATABASE_NAME` | `Shadow-XFilter` |  |
| `DB_SIZE_CAP_MB` | `512` |  |
| `DB_SIZE_MARGIN_PCT` | `10` | free space kept in each database, in percent (10% of 512 MB is about 51 MB) |

## Search and results

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `MAX_RESULTS` | `10` |  |
| `BUTTON_MODE` | `false` | true: filename + size in ONE button; false: two buttons |
| `LINK_RESULTS` | `false` | true: hyperlink list instead of buttons |
| `INDEX_CAPTION` | `true` |  |
| `PM_AUTO_DELETE` | `true` |  |
| `TITLE_INDEX_LIMIT` | `100000` | titles kept in memory for "did you mean" suggestions |
| `SEND_ALL` | `true` |  |
| `INLINE_SEARCH` | `true` | also enable inline mode for the bot in @BotFather (/setinline) |
| `PROTECT_CONTENT` | `false` |  |
| `COLORED_BUTTONS` | `true` |  |
| `RICH_MESSAGES` | `true` | table-style help and settings screens |

## Texts, branding and images

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `WELCOME_TEXT` | `Hi {name}! 👋\n\nSend me a movie or series name.` |  |
| `FILE_CAPTION` | `<b>{file_name}</b>\n\n💾 {file_size}` |  |
| `OWNER_NAME` | `𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬 👑` |  |
| `INSTAGRAM_URL` | — |  |
| `YOUTUBE_URL` | — |  |
| `PICS` | — |  |
| `DEFAULT_POSTER` | — | optional image URL; or use /setdefaultposter |
| `LANDSCAPE_POSTER` | `true` | true: landscape backdrop when TMDB has one; false: portrait poster |

## Requests and update channels

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `BIN_CHANNEL` | — |  |
| `REQUEST_TTL_DAYS` | `30` |  |
| `RECORD_REQUESTS` | `true` |  |
| `NOTIFY_REQUESTS` | `true` |  |
| `UPDATE_QUIET_SECONDS` | `4` | short pause to group files before posting |
| `AUTO_POST_REQUESTS` | `true` | post every missed search to the request channel |
| `UPDATE_COOLDOWN_HOURS` | `72` | new files edit the same post for this long |

## Library cleaning

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `EXTRA_BAD_WORDS` | — | comma separated, added to the built-in list |
| `LEARN_BAD_WORDS` | `true` | propose new junk words for your approval |
| `LEARN_MIN_FILES` | `25` |  |
| `LEARN_MIN_TITLES` | `10` |  |
| `DEDUPE_OLD_FILES` | `true` | a re-upload with the same name and exact size replaces the older one |

## Top 10 and releases

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `DIGEST_DEFAULT` | `weekly` | per-group default: off / daily / weekly / monthly (change with /settings) |
| `DIGEST_HOUR` | `18` | local time |
| `DIGEST_WEEKDAY` | `6` | 0=Monday ... 6=Sunday (weekly digest) |
| `DIGEST_MONTH_DAY` | `1` | day of month (monthly digest) |
| `TOP_POSTER` | `true` | include the #1 title's poster (per-group toggle in /settings) |
| `TOP_COOLDOWN_SECONDS` | `60` | per-chat limit for /top and /topseries |
| `RELEASE_REGIONS` | `IN,US,KR,JP,GB` |  |
| `RELEASE_LANGUAGES` | `hi,ta,te,ml,kn,en,ko,ja` | TMDB language codes |
| `RELEASES_COOLDOWN_SECONDS` | `30` |  |
| `TMDB_LANGUAGE` | `en-US` |  |
| `TMDB_REGION` | `IN` | country used for the OTT (streaming) list |

## Access control

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `FORCE_SUBSCRIBE` | `false` |  |
| `FSUB_AUTO_APPROVE` | `false` | approve join requests automatically |
| `VERIFICATION` | `false` |  |
| `VERIFY_GAP_HOURS` | `12` | access hours per stage, e.g. 12 or 12,12,24 |
| `VERIFY_MIN_SECONDS` | `15` | finishing faster than this is rejected |
| `VERIFY_LINK_MINUTES` | `60` | how long a verification link stays valid |

## Premium

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `PREMIUM_UPI` | `true` |  |
| `PREMIUM_STARS` | `true` |  |
| `UPI_QR` | — | image URL, or send the QR to the bot with /setqr |
| `PREMIUM_LOG_CHANNEL` | — | defaults to LOG_CHANNEL |
| `REFERRALS` | `true` |  |
| `REFERRAL_TARGET` | `10` | new users per reward |
| `REFERRAL_REWARD_DAYS` | `7` |  |
| `REDEEM_CODES` | `true` |  |
| `EXPIRY_REMINDERS` | `true` |  |
| `REMINDER_DAYS` | `3,1` |  |

## IMDb, filters and streaming

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `IMDB_COMMAND` | `true` |  |
| `IMDB_PLOT_MODE` | `card` | card = plot inside the card; telegraph = short plot + "Read full" page |
| `OMDB_API_KEY` | — | optional: adds the IMDb rating to /imdb cards |
| `CHAT_FILTERS` | `true` |  |
| `STREAM_LINK_HOURS` | `6` |  |
| `STREAM_MAX_CONCURRENT` | `5` |  |
| `MAINTENANCE_MODE` | `false` |  |

## Hosting

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `PORT` | `8080` |  |
| `LOG_LEVEL` | `INFO` |  |
| `SESSION_IN_MEMORY` | `true` |  |
| `SESSION_NAME` | `Shadow-XFilter` |  |
