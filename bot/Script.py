"""Every user-facing message and button label of the bot, in one place.

HOW TO EDIT
  * Change only the text between the quotes. Keep the {placeholders} as they are.
  * Messages use Telegram HTML (<b>, <i>, <code>, <blockquote>). Pop-up alerts are plain text.
  * Restart the bot after saving.

CONTENTS (search for "PART 1", "PART 2" ... to jump)
  PART 1 — MOST EDITED  ·  welcome, help, about and file messages
  PART 2 — USER MESSAGES
  PART 3 — HELP MENU AND /admin_cmds
  PART 4 — GROUPS
  PART 5 — BOT ADMIN (only you see these)
  PART 6 — BUTTON LABELS
  PART 7 — POP-UP ALERTS (plain text, 200 characters at most)
  PART 8 — TECHNICAL (rarely needs changes)
"""


class script(object):

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 1 — MOST EDITED  ·  welcome, help, about and file messages
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Start menu and greetings ──────────
    START_TXT = """<b>ʜᴇʏ {name}, {greeting}</b>

<b>🤖 ɪ ᴀᴍ <a href=https://t.me/{username}>{bot_name}</a>, ᴛʜᴇ ᴍᴏꜱᴛ ᴀᴅᴠᴀɴᴄᴇᴅ ᴀᴜᴛᴏ ꜰɪʟᴛᴇʀ ʙᴏᴛ ᴡɪᴛʜ ᴘʀᴇᴍɪᴜᴍ ꜰᴇᴀᴛᴜʀᴇꜱ.</b>"""
    GOOD_MORNING = 'ɢᴏᴏᴅ ᴍᴏʀɴɪɴɢ 🌞'
    GOOD_AFTERNOON = 'ɢᴏᴏᴅ ᴀꜰᴛᴇʀɴᴏᴏɴ 🌓'
    GOOD_EVENING = 'ɢᴏᴏᴅ ᴇᴠᴇɴɪɴɢ 🌘'
    GOOD_NIGHT = 'ɢᴏᴏᴅ ɴɪɢʜᴛ 🌑'

    # ────────── How to search (Help) ──────────
    HELP_TXT = """<b>✨ ʜᴏᴡ ᴛᴏ ꜱᴇᴀʀᴄʜ ✨

1️⃣ ᴄʜᴇᴄᴋ ᴛʜᴇ ᴇxᴀᴄᴛ ᴛɪᴛʟᴇ ᴏɴ ɢᴏᴏɢʟᴇ.
2️⃣ ꜱᴇɴᴅ ᴛʜᴇ ᴛɪᴛʟᴇ ʜᴇʀᴇ ᴏʀ ɪɴ ᴛʜᴇ ɢʀᴏᴜᴘ.

🎬 ᴍᴏᴠɪᴇꜱ : ᴀᴅᴅ ᴛʜᴇ ʀᴇʟᴇᴀꜱᴇ ʏᴇᴀʀ. ᴛʜᴇʀᴇ ɪꜱ <code>Don 1978</code> ᴀɴᴅ <code>Don 2006</code>, ᴛʜᴇ ꜱᴀᴍᴇ ɴᴀᴍᴇ ʙᴜᴛ ᴅɪꜰꜰᴇʀᴇɴᴛ ꜰɪʟᴍꜱ.

📺 ꜱᴇʀɪᴇꜱ : <code>Money Heist S02</code> ꜰᴏʀ ᴀ ꜱᴇᴀꜱᴏɴ, <code>Money Heist S02E05</code> ꜰᴏʀ ᴏɴᴇ ᴇᴘɪꜱᴏᴅᴇ.

🗣 ʟᴀɴɢᴜᴀɢᴇ : <code>RRR Hindi</code>
<blockquote>⚠️ ᴀᴠᴏɪᴅ:
❌ ᴇxᴛʀᴀ ᴡᴏʀᴅꜱ ʟɪᴋᴇ ᴍᴏᴠɪᴇ, ꜰɪʟᴍ, ꜱᴇʀɪᴇꜱ, ᴅᴜʙ ᴏʀ ᴅᴜʙʙᴇᴅ.
❌ ꜱʏᴍʙᴏʟꜱ ʟɪᴋᴇ ! @ # $ % * ᴀɴᴅ _
❌ ᴡʀᴏɴɢ ꜱᴘᴇʟʟɪɴɢꜱ ᴀɴᴅ ᴇxᴛʀᴀ ꜱᴘᴀᴄᴇꜱ.</blockquote></b>"""

    # ────────── About and disclaimer ──────────
    ABOUT_TXT = """<b>╭────[ ᴍʏ ᴅᴇᴛᴀɪʟs ]────⍟
├⍟ Mʏ Nᴀᴍᴇ : <a href=https://t.me/{username}>{bot_name}</a>
├⍟ Oᴡɴᴇʀ : <a href="{owner_url}">{owner_name}</a>
├⍟ Lɪʙʀᴀʀʏ : <a href='https://kurigram.icu/'>ᴋᴜʀɪɢʀᴀᴍ</a>
├⍟ Lᴀɴɢᴜᴀɢᴇ : <a href='https://www.python.org/'>ᴘʏᴛʜᴏɴ 𝟹</a>
├⍟ Dᴀᴛᴀʙᴀsᴇ : <a href='https://www.mongodb.com/'>ᴍᴏɴɢᴏ ᴅʙ</a>
├⍟ Bᴏᴛ Sᴇʀᴠᴇʀ : ᴄʟᴏᴜᴅ / ᴠᴘs
├⍟ Bᴜɪʟᴅ Sᴛᴀᴛᴜs : ᴠ1.0.0 [ ꜱᴛᴀʙʟᴇ ]
╰───────────────⍟</b>"""
    DISCLAIMER_TXT = """<b>ᴛʜɪꜱ ɪꜱ ᴀɴ ᴏᴘᴇɴ-ꜱᴏᴜʀᴄᴇ ᴘʀᴏᴊᴇᴄᴛ.

ᴀʟʟ ᴛʜᴇ ꜰɪʟᴇꜱ ɪɴ ᴛʜɪꜱ ʙᴏᴛ ᴀʀᴇ ꜰʀᴇᴇʟʏ ᴀᴠᴀɪʟᴀʙʟᴇ ᴏɴ ᴛʜᴇ ɪɴᴛᴇʀɴᴇᴛ ᴏʀ ᴘᴏꜱᴛᴇᴅ ʙʏ ꜱᴏᴍᴇʙᴏᴅʏ ᴇʟꜱᴇ. ᴊᴜꜱᴛ ꜰᴏʀ ᴇᴀꜱʏ ꜱᴇᴀʀᴄʜɪɴɢ ᴛʜɪꜱ ʙᴏᴛ ɪꜱ ɪɴᴅᴇxɪɴɢ ꜰɪʟᴇꜱ ᴡʜɪᴄʜ ᴀʀᴇ ᴀʟʀᴇᴀᴅʏ ᴜᴘʟᴏᴀᴅᴇᴅ ᴏɴ ᴛᴇʟᴇɢʀᴀᴍ. ᴡᴇ ʀᴇꜱᴘᴇᴄᴛ ᴀʟʟ ᴛʜᴇ ᴄᴏᴘʏʀɪɢʜᴛ ʟᴀᴡꜱ ᴀɴᴅ ᴡᴏʀᴋ ɪɴ ᴄᴏᴍᴘʟɪᴀɴᴄᴇ ᴡɪᴛʜ ᴅᴍᴄᴀ ᴀɴᴅ ᴇᴜᴄᴅ. ɪꜰ ᴀɴʏᴛʜɪɴɢ ɪꜱ ᴀɢᴀɪɴꜱᴛ ʟᴀᴡ ᴘʟᴇᴀꜱᴇ ᴄᴏɴᴛᴀᴄᴛ ᴍᴇ ꜱᴏ ᴛʜᴀᴛ ɪᴛ ᴄᴀɴ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ᴀꜱᴀᴘ. ɪᴛ ɪꜱ ꜰᴏʀʙɪᴅᴅᴇɴ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ, ꜱᴛʀᴇᴀᴍ, ʀᴇᴘʀᴏᴅᴜᴄᴇ, ꜱʜᴀʀᴇ ᴏʀ ᴄᴏɴꜱᴜᴍᴇ ᴄᴏɴᴛᴇɴᴛ ᴡɪᴛʜᴏᴜᴛ ᴇxᴘʟɪᴄɪᴛ ᴘᴇʀᴍɪꜱꜱɪᴏɴ ꜰʀᴏᴍ ᴛʜᴇ ᴄᴏɴᴛᴇɴᴛ ᴄʀᴇᴀᴛᴏʀ ᴏʀ ʟᴇɢᴀʟ ᴄᴏᴘʏʀɪɢʜᴛ ʜᴏʟᴅᴇʀ. ɪꜰ ʏᴏᴜ ʙᴇʟɪᴇᴠᴇ ᴛʜɪꜱ ʙᴏᴛ ɪꜱ ᴠɪᴏʟᴀᴛɪɴɢ ʏᴏᴜʀ ɪɴᴛᴇʟʟᴇᴄᴛᴜᴀʟ ᴘʀᴏᴘᴇʀᴛʏ, ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ʀᴇꜱᴘᴇᴄᴛɪᴠᴇ ᴄʜᴀɴɴᴇʟꜱ ꜰᴏʀ ʀᴇᴍᴏᴠᴀʟ. ᴛʜᴇ ʙᴏᴛ ᴅᴏᴇꜱ ɴᴏᴛ ᴏᴡɴ ᴀɴʏ ᴏꜰ ᴛʜᴇꜱᴇ ᴄᴏɴᴛᴇɴᴛꜱ, ɪᴛ ᴏɴʟʏ ɪɴᴅᴇxᴇꜱ ᴛʜᴇ ꜰɪʟᴇꜱ ꜰʀᴏᴍ ᴛᴇʟᴇɢʀᴀᴍ. 
</b>"""

    # ────────── File caption and delivery ──────────
    CAPTION = """<b>{file_name}</b>

✯ ━━━━━ ✧ ━━ ✧ ━━━━━✯

<b>✅ ɪᴍᴘᴏʀᴛᴀɴᴛ !!</b>
<blockquote>🎧 <b>ᴜꜱᴇ <u>ᴠʟᴄ ᴘʟᴀʏᴇʀ</u> ᴏʀ <u>ᴍx ᴘʟᴀʏᴇʀ</u> ꜰᴏʀ ᴀᴜᴅɪᴏ ɪꜱꜱᴜᴇꜱ</b>
📺 <b>ᴀᴜᴅɪᴏ ꜰɪx ᴛᴜᴛᴏʀɪᴀʟ: <a href="https://t.me/CineVerseTutorial/166">ᴄʟɪᴄᴋ ʜᴇʀᴇ</a></b></blockquote>

✯ ━━━━━ ✧ ━━ ✧ ━━━━━✯

⚜️ <b>ᴘᴏᴡᴇʀᴇᴅ ʙʏ : <a href="{updates_url}">ꜱʜᴀᴅᴏᴡ xꜰɪʟᴛᴇʀ</a></b>
🤖 <b>ʙᴏᴛ : <a href="https://t.me/{bot_username}">{bot_name}</a></b>

📢 <a href="{updates_url}">ᴜᴘᴅᴀᴛᴇꜱ ᴄʜᴀɴɴᴇʟ</a>
💬 <a href="{support_url}">ꜱᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</a>{search_group}

❤️ <b>ᴇɴᴊᴏʏ ꜱᴛʀᴇᴀᴍɪɴɢ &amp; ʜᴀᴘᴘʏ ᴡᴀᴛᴄʜɪɴɢ!</b>"""
    CAPTION_SEARCH_GROUP = '\n🔎 <a href="{url}">ꜱᴇᴀʀᴄʜ ɢʀᴏᴜᴘ</a>'
    DEL_MSG = """⚠️ ᴛʜɪꜱ ᴍᴏᴠɪᴇ ꜰɪʟᴇ/ᴠɪᴅᴇᴏ ᴡɪʟʟ ʙᴇ ᴅᴇʟᴇᴛᴇᴅ ɪɴ <b><u><code>{duration}</code></u></b>

<blockquote expandable><b><i>ᴘʟᴇᴀꜱᴇ ꜰᴏʀᴡᴀʀᴅ ᴛʜɪꜱ ꜰɪʟᴇ ꜱᴏᴍᴇᴡʜᴇʀᴇ ᴇʟꜱᴇ ᴀɴᴅ ᴅᴏᴡɴʟᴏᴀᴅ ɪᴛ ꜰʀᴏᴍ ᴛʜᴇʀᴇ</i></b></blockquote>"""
    FILE_GONE_TXT = '<b>😌 ᴛʜɪꜱ ꜰɪʟᴇ ɪꜱ ɴᴏ ʟᴏɴɢᴇʀ ᴀᴠᴀɪʟᴀʙʟᴇ.</b>'
    SEND_FAILED_TXT = "<b>⚠️ ɪ ᴄᴏᴜʟᴅɴ'ᴛ ꜱᴇɴᴅ ᴛʜᴀᴛ ꜰɪʟᴇ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ.</b>"
    INLINE_FILE_TXT = """<b>{file_name}</b>
💾 <b>ꜱɪᴢᴇ:</b> {size}"""

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 2 — USER MESSAGES
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Searching and results ──────────
    SEARCHING_TXT = '<b><i> sᴇᴀʀᴄʜɪɴɢ ғᴏʀ {query} 🔎</i></b>'
    AI_CHECKING_TXT = '🤖 ᴘʟᴇᴀꜱᴇ ᴡᴀɪᴛ, ᴀɪ ɪꜱ ᴄʜᴇᴄᴋɪɴɢ ʏᴏᴜʀ ꜱᴘᴇʟʟɪɴɢ...'
    SPELLING_ERROR_TXT = """<b>‼️ ɴᴏᴛ ꜰᴏᴜɴᴅ, ᴄʜᴇᴄᴋ ᴛʜᴇ ꜱᴘᴇʟʟɪɴɢ!

✨ ʜᴏᴡ ᴛᴏ ꜱᴇᴀʀᴄʜ ᴄᴏʀʀᴇᴄᴛʟʏ ✨

🎬 ᴍᴏᴠɪᴇꜱ: ᴀʟᴡᴀʏꜱ ɪɴᴄʟᴜᴅᴇ ᴛʜᴇ ʀᴇʟᴇᴀꜱᴇ ʏᴇᴀʀ ᴛᴏ ᴀᴠᴏɪᴅ ᴄᴏɴꜰᴜꜱɪᴏɴ. ᴇxᴀᴍᴘʟᴇ: <code>Don 1978</code> ᴏʀ <code>Don 2006</code>.

📺 ꜱᴇʀɪᴇꜱ: ᴍᴇɴᴛɪᴏɴ ᴛʜᴇ ꜱᴇᴀꜱᴏɴ ᴏʀ ᴇᴘɪꜱᴏᴅᴇ. ᴇxᴀᴍᴘʟᴇ: <code>Money Heist S02</code> (ꜱᴇᴀꜱᴏɴ) | <code>Money Heist S02E05</code> (ᴇᴘɪꜱᴏᴅᴇ).

🗣 ʟᴀɴɢᴜᴀɢᴇ: ᴀᴅᴅ ʏᴏᴜʀ ᴘʀᴇꜰᴇʀʀᴇᴅ ʟᴀɴɢᴜᴀɢᴇ. ᴇxᴀᴍᴘʟᴇ: <code>RRR Hindi</code>.

<blockquote>⚠️ ᴀᴠᴏɪᴅ:
❌ ᴇxᴛʀᴀ ᴡᴏʀᴅꜱ ʟɪᴋᴇ ᴍᴏᴠɪᴇ, ꜰɪʟᴍ, ꜱᴇʀɪᴇꜱ, ᴅᴜʙ ᴏʀ ᴅᴜʙʙᴇᴅ.
❌ ꜱʏᴍʙᴏʟꜱ ʟɪᴋᴇ ! @ # $ % * ᴀɴᴅ _
❌ ᴡʀᴏɴɢ ꜱᴘᴇʟʟɪɴɢꜱ ᴀɴᴅ ᴇxᴛʀᴀ ꜱᴘᴀᴄᴇꜱ.</blockquote>

💡 ᴘʀᴏ ᴛɪᴘ: ᴋᴇᴇᴘ ʏᴏᴜʀ ꜱᴇᴀʀᴄʜ ᴄʟᴇᴀɴ, ᴘʀᴇᴄɪꜱᴇ ᴀɴᴅ ᴇxᴀᴄᴛ ꜰᴏʀ ʙᴇꜱᴛ ʀᴇꜱᴜʟᴛꜱ!

😊 ɴᴏ ᴡᴏʀʀɪᴇꜱ, ᴄʜᴏᴏꜱᴇ ᴛʜᴇ ᴄᴏʀʀᴇᴄᴛ ᴏɴᴇ ʙᴇʟᴏᴡ 👇</b>"""
    NOT_FOUND_TXT = """<b>😌 ᴛʜɪꜱ ᴛɪᴛʟᴇ ɪꜱ ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʏᴇᴛ.
📩 ʏᴏᴜʀ ꜱᴇᴀʀᴄʜ ɪꜱ ɴᴏᴛᴇᴅ. ᴛᴀᴘ ʀᴇǫᴜᴇꜱᴛ ʙᴇʟᴏᴡ ᴛᴏ ᴀᴅᴅ ᴅᴇᴛᴀɪʟꜱ.

✨ ʜᴏᴡ ᴛᴏ ꜱᴇᴀʀᴄʜ ᴄᴏʀʀᴇᴄᴛʟʏ ✨

🎬 ᴍᴏᴠɪᴇꜱ: ᴀʟᴡᴀʏꜱ ɪɴᴄʟᴜᴅᴇ ᴛʜᴇ ʀᴇʟᴇᴀꜱᴇ ʏᴇᴀʀ ᴛᴏ ᴀᴠᴏɪᴅ ᴄᴏɴꜰᴜꜱɪᴏɴ. ᴇxᴀᴍᴘʟᴇ: <code>Don 1978</code> ᴏʀ <code>Don 2006</code>.

📺 ꜱᴇʀɪᴇꜱ: ᴍᴇɴᴛɪᴏɴ ᴛʜᴇ ꜱᴇᴀꜱᴏɴ ᴏʀ ᴇᴘɪꜱᴏᴅᴇ. ᴇxᴀᴍᴘʟᴇ: <code>Money Heist S02</code> (ꜱᴇᴀꜱᴏɴ) | <code>Money Heist S02E05</code> (ᴇᴘɪꜱᴏᴅᴇ).

🗣 ʟᴀɴɢᴜᴀɢᴇ: ᴀᴅᴅ ʏᴏᴜʀ ᴘʀᴇꜰᴇʀʀᴇᴅ ʟᴀɴɢᴜᴀɢᴇ. ᴇxᴀᴍᴘʟᴇ: <code>RRR Hindi</code>.

<blockquote>⚠️ ᴀᴠᴏɪᴅ:
❌ ᴇxᴛʀᴀ ᴡᴏʀᴅꜱ ʟɪᴋᴇ ᴍᴏᴠɪᴇ, ꜰɪʟᴍ, ꜱᴇʀɪᴇꜱ, ᴅᴜʙ ᴏʀ ᴅᴜʙʙᴇᴅ.
❌ ꜱʏᴍʙᴏʟꜱ ʟɪᴋᴇ ! @ # $ % * ᴀɴᴅ _
❌ ᴡʀᴏɴɢ ꜱᴘᴇʟʟɪɴɢꜱ ᴀɴᴅ ᴇxᴛʀᴀ ꜱᴘᴀᴄᴇꜱ.</blockquote>

💡 ᴘʀᴏ ᴛɪᴘ: ᴋᴇᴇᴘ ʏᴏᴜʀ ꜱᴇᴀʀᴄʜ ᴄʟᴇᴀɴ, ᴘʀᴇᴄɪꜱᴇ ᴀɴᴅ ᴇxᴀᴄᴛ ꜰᴏʀ ʙᴇꜱᴛ ʀᴇꜱᴜʟᴛꜱ!</b>"""
    CARD_TITLE = '<b>{title}</b>'
    CARD_RATING = 'ʀᴀᴛɪɴɢ : {value}'
    CARD_GENRE = 'ɢᴇɴʀᴇ : {value}'
    CARD_AUDIO = 'ᴀᴜᴅɪᴏ : {value}'
    CARD_OTT = 'ᴏᴛᴛ : {value}'
    CARD_SHOWN_IN = 'sʜᴏᴡɴ ɪɴ : {seconds} <i>sᴇᴄ</i>⚡️'
    CARD_REQ_BY = '<b>ʀᴇǫ ʙʏ : {mention}</b>'
    CARD_FILES_HERE = '<b><u>Your Requested Files Are Here</u></b>'
    NO_FILTER_MATCH = """📂 <b>ꜰɪʟᴇꜱ:</b> 0 — <i>{query}</i>

<b>😌 ɴᴏ ꜰɪʟᴇꜱ ᴍᴀᴛᴄʜ ᴛʜᴇꜱᴇ ꜰɪʟᴛᴇʀꜱ.</b>"""
    PICKER_TXT = '<b>🎛 ꜱᴇʟᴇᴄᴛ ʏᴏᴜʀ {label} 👇</b>'
    FILES_UNAVAILABLE = "<b>😌 ᴛʜᴏꜱᴇ ꜰɪʟᴇꜱ ᴀʀᴇɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.</b>"
    PM_SEARCH_OFF_SHORT = 'ꜱᴇᴀʀᴄʜ ɪꜱ ᴏɴʟʏ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ᴏᴜʀ ɢʀᴏᴜᴘ.'
    PM_SEARCH_DISABLED_TXT = """<b>🙋 ʜᴇʏ {name} 😍,

ʏᴏᴜ ᴄᴀɴ sᴇᴀʀᴄʜ ғᴏʀ ᴍᴏᴠɪᴇs ᴏɴʟʏ ᴏɴ ᴏᴜʀ ᴍᴏᴠɪᴇ ɢʀᴏᴜᴘ. ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ ᴛᴏ sᴇᴀʀᴄʜ ғᴏʀ ᴍᴏᴠɪᴇs ᴏɴ ᴅɪʀᴇᴄᴛ ʙᴏᴛ. ᴘʟᴇᴀsᴇ ᴊᴏɪɴ ᴏᴜʀ ᴍᴏᴠɪᴇ ɢʀᴏᴜᴘ ᴜsɪɴɢ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴀɴᴅ sᴇᴀʀᴄʜ ʏᴏᴜʀ ғᴀᴠᴏʀɪᴛᴇ ᴍᴏᴠɪᴇ ᴛʜᴇʀᴇ 👇</b>"""
    LINK_EXPIRED_TXT = '<b>‼️ ʟɪɴᴋ ᴇxᴘɪʀᴇᴅ, ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ...</b>'
    FILTER_LABELS = {
        'q': 'Qᴜᴀʟɪᴛʏ',
        'l': 'Lᴀɴɢᴜᴀɢᴇ',
        's': 'Sᴇᴀꜱᴏɴ',
        'e': 'Eᴘɪꜱᴏᴅᴇ',
        'y': 'Yᴇᴀʀ',
    }
    SEASON_N = 'ꜱᴇᴀꜱᴏɴ {value}'
    EPISODE_N = 'ᴇᴘɪꜱᴏᴅᴇ {value}'

    # ────────── Requests ──────────
    REQUEST_GUIDE = """<b>✨ ʜᴏᴡ ᴛᴏ ʀᴇǫᴜᴇꜱᴛ ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ ᴄᴏɴᴛᴇɴᴛ ✨

📌 ʙᴇꜰᴏʀᴇ ʏᴏᴜ ꜱᴜʙᴍɪᴛ, ꜰᴏʟʟᴏᴡ ᴛʜᴇꜱᴇ ɢᴜɪᴅᴇʟɪɴᴇꜱ:

1️⃣ ᴡʀɪᴛᴇ ᴛʜᴇ ᴄᴏʀʀᴇᴄᴛ ᴀɴᴅ ᴄᴏᴍᴘʟᴇᴛᴇ ᴛɪᴛʟᴇ.
➤ <code>Interstellar</code>

2️⃣ ᴀᴅᴅ ᴛʜᴇ ʀᴇʟᴇᴀꜱᴇ ʏᴇᴀʀ ᴛᴏ ᴀᴠᴏɪᴅ ᴄᴏɴꜰᴜꜱɪᴏɴ.
➤ <code>Interstellar 2014</code>

3️⃣ ᴍᴇɴᴛɪᴏɴ ᴛʜᴇ ʟᴀɴɢᴜᴀɢᴇ ʏᴏᴜ ɴᴇᴇᴅ.
➤ <code>Interstellar 2014 Hindi</code>

4️⃣ ꜰᴏʀ ꜱᴇʀɪᴇꜱ, ᴜꜱᴇ ᴛʜᴇ ꜱᴇᴀꜱᴏɴ / ᴇᴘɪꜱᴏᴅᴇ ꜰᴏʀᴍᴀᴛ.
➤ <code>Dark S01 Hindi</code>
➤ <code>Dark S02E05 English</code>
❌ ᴀᴠᴏɪᴅ <code>Season 1</code>, <code>S1</code>, <code>Episode 1</code>

5️⃣ ꜱᴋɪᴘ ᴇxᴛʀᴀ ᴡᴏʀᴅꜱ, ꜱʏᴍʙᴏʟꜱ ᴀɴᴅ ᴡʀᴏɴɢ ꜱᴘᴇʟʟɪɴɢꜱ.
❌ ᴡᴏʀᴅꜱ: <code>movie</code>, <code>film</code>, <code>send</code>, <code>please</code>, <code>dubbed</code>
❌ ꜱʏᴍʙᴏʟꜱ: <code>! @ # $ % * _</code>

<blockquote>⚠️ ᴅᴏɴ'ᴛ ꜱᴜʙᴍɪᴛ ᴅᴜᴘʟɪᴄᴀᴛᴇ ʀᴇǫᴜᴇꜱᴛꜱ.
⏳ ᴘʟᴇᴀꜱᴇ ᴡᴀɪᴛ ᴀᴛ ʟᴇᴀꜱᴛ 24 ʜᴏᴜʀꜱ. ᴡᴇ'ʟʟ ᴍᴇꜱꜱᴀɢᴇ ʏᴏᴜ ᴡʜᴇɴ ɪᴛ'ꜱ ᴀᴠᴀɪʟᴀʙʟᴇ.
👤 ꜱᴛɪʟʟ ᴍɪꜱꜱɪɴɢ ᴀꜰᴛᴇʀ 24 ʜᴏᴜʀꜱ? ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴀᴅᴍɪɴ.</blockquote>
📩 ᴛᴀᴘ ꜱᴜʙᴍɪᴛ ᴀ ʀᴇǫᴜᴇꜱᴛ ʙᴇʟᴏᴡ!</b>{extra}"""
    REQUEST_GUIDE_QUERY = """

<blockquote>📨 ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ : <code>{query}</code></blockquote>"""
    REQUEST_GUIDE_EMPTY = """

<blockquote>✍️ ꜱᴇɴᴅ ʏᴏᴜʀ ᴛɪᴛʟᴇ ʟɪᴋᴇ ᴛʜɪꜱ: <code>/request Interstellar 2014 Hindi</code></blockquote>"""
    REQUEST_SENT_TXT = """<b>✅ ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ʜᴀꜱ ʙᴇᴇɴ ꜱᴜʙᴍɪᴛᴛᴇᴅ!

<blockquote>🎬 <code>{query}</code></blockquote>

ᴡᴇ'ʟʟ ᴍᴇꜱꜱᴀɢᴇ ʏᴏᴜ ᴀꜱ ꜱᴏᴏɴ ᴀꜱ ɪᴛ'ꜱ ᴀᴠᴀɪʟᴀʙʟᴇ.</b>"""
    REQUESTS_OFF_TXT = '<b>ʀᴇǫᴜᴇꜱᴛꜱ ᴀʀᴇ ᴛᴜʀɴᴇᴅ ᴏꜰꜰ ʀɪɢʜᴛ ɴᴏᴡ.</b>'
    NOW_AVAILABLE_TXT = """<b>👋 ʜᴇʏ,

ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ ɴᴏᴡ ᴀᴠᴀɪʟᴀʙʟᴇ ✅

<blockquote>🔍 ꜱᴇᴀʀᴄʜ : <code>{query}</code></blockquote>

📝 ɢᴇᴛ ɪᴛ ʜᴇʀᴇ : 👇</b>"""
    NOW_AVAILABLE_GROUP_TXT = """<b>👋 {names}

ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ ɴᴏᴡ ᴀᴠᴀɪʟᴀʙʟᴇ ✅

<blockquote>🔍 ꜱᴇᴀʀᴄʜ : <code>{query}</code></blockquote></b>"""

    # ────────── Force subscribe ──────────
    FORCESUB_TXT = """<b>👋 ʜᴇʟʟᴏ {name}

🛑 ʏᴏᴜ ᴍᴜsᴛ ᴊᴏɪɴ ᴛʜᴇ ʀᴇǫᴜɪʀᴇᴅ ᴄʜᴀɴɴᴇʟs ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ.

<blockquote>👉 ᴊᴏɪɴ ᴀʟʟ ᴛʜᴇ ʙᴇʟᴏᴡ ᴄʜᴀɴɴᴇʟs ᴀɴᴅ ᴛʀʏ ᴀɢᴀɪɴ.</blockquote></b>"""

    # ────────── Verification ──────────
    VERIFICATION_TEXT = """<b><i>👋 ʜᴇʏ {name},

📌 ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴠᴇʀɪꜰɪᴇᴅ ᴛᴏᴅᴀʏ, ᴘʟᴇᴀꜱᴇ ᴄʟɪᴄᴋ ᴏɴ ᴠᴇʀɪꜰʏ & ɢᴇᴛ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇꜱꜱ ᴜɴᴛɪʟ ʏᴏᴜʀ ɴᴇxᴛ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ.

#ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ:- {stage}/{stages} ✓

ɪꜰ ʏᴏᴜ ᴡᴀɴᴛ ᴅɪʀᴇᴄᴛ ꜰɪʟᴇs ᴛʜᴇɴ ʏᴏᴜ ᴄᴀɴ ᴛᴀᴋᴇ ᴘʀᴇᴍɪᴜᴍ sᴇʀᴠɪᴄᴇ (ɴᴏ ɴᴇᴇᴅ ᴛᴏ ᴠᴇʀɪꜰʏ).

⏳ ᴀᴄᴄᴇꜱꜱ ᴀꜰᴛᴇʀ ᴠᴇʀɪꜰʏɪɴɢ : {duration}</i></b>"""
    SECOND_VERIFICATION_TEXT = """<b><i>👋 ʜᴇʏ {name},

📌 ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴠᴇʀɪꜰɪᴇᴅ, ᴛᴀᴘ ᴏɴ ᴛʜᴇ ᴠᴇʀɪꜰʏ ʟɪɴᴋ ᴀɴᴅ ɢᴇᴛ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇss ꜰᴏʀ ᴛɪʟʟ ɴᴇxᴛ ᴠᴇʀɪғɪᴄᴀᴛɪᴏɴ.

#ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ:- {stage}/{stages} ✓

ɪꜰ ʏᴏᴜ ᴡᴀɴᴛ ᴅɪʀᴇᴄᴛ ꜰɪʟᴇs ᴛʜᴇɴ ʏᴏᴜ ᴄᴀɴ ᴛᴀᴋᴇ ᴘʀᴇᴍɪᴜᴍ sᴇʀᴠɪᴄᴇ (ɴᴏ ɴᴇᴇᴅ ᴛᴏ ᴠᴇʀɪꜰʏ).

⏳ ᴀᴄᴄᴇꜱꜱ ᴀꜰᴛᴇʀ ᴠᴇʀɪꜰʏɪɴɢ : {duration}</i></b>"""
    THIRD_VERIFICATION_TEXT = """<b><i>👋 ʜᴇʏ {name},

📌 ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴠᴇʀɪꜰɪᴇᴅ, ᴛᴀᴘ ᴏɴ ᴛʜᴇ ᴠᴇʀɪꜰʏ ʟɪɴᴋ & ɢᴇᴛ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇss ꜰᴏʀ ᴛʜᴇ ɴᴇxᴛ ꜰᴜʟʟ ᴅᴀʏ.

#ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ:- {stage}/{stages} ✓

ɪꜰ ʏᴏᴜ ᴡᴀɴᴛ ᴅɪʀᴇᴄᴛ ꜰɪʟᴇs ᴛʜᴇɴ ʏᴏᴜ ᴄᴀɴ ᴛᴀᴋᴇ ᴘʀᴇᴍɪᴜᴍ sᴇʀᴠɪᴄᴇ (ɴᴏ ɴᴇᴇᴅ ᴛᴏ ᴠᴇʀɪꜰʏ)

⏳ ᴀᴄᴄᴇꜱꜱ ᴀꜰᴛᴇʀ ᴠᴇʀɪꜰʏɪɴɢ : {duration}</i></b>"""
    VERIFY_COMPLETE_TEXT = """<b><i>👋 ʜᴇʏ {name},

ʏᴏᴜ ʜᴀᴠᴇ ᴄᴏᴍᴘʟᴇᴛᴇᴅ ᴛʜᴇ 1ꜱᴛ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ✓

ɴᴏᴡ ʏᴏᴜ ʜᴀᴠᴇ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇss ꜰᴏʀ ɴᴇxᴛ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ.

⏳ ᴠᴀʟɪᴅ ꜰᴏʀ : {duration}</i></b>"""
    SECOND_VERIFY_COMPLETE_TEXT = """<b><i>👋 ʜᴇʏ {name},

ʏᴏᴜ ʜᴀᴠᴇ ᴄᴏᴍᴘʟᴇᴛᴇᴅ ᴛʜᴇ 2ɴᴅ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ✓

ɴᴏᴡ ʏᴏᴜ ʜᴀᴠᴇ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇss ꜰᴏʀ ɴᴇxᴛ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ.

⏳ ᴠᴀʟɪᴅ ꜰᴏʀ : {duration}</i></b>"""
    THIRD_VERIFY_COMPLETE_TEXT = """<b><i>👋 ʜᴇʏ {name},

ʏᴏᴜ ʜᴀᴠᴇ ᴄᴏᴍᴘʟᴇᴛᴇᴅ ᴛʜᴇ 3ʀᴅ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ✓

ɴᴏᴡ ʏᴏᴜ ʜᴀᴠᴇ ᴜɴʟɪᴍɪᴛᴇᴅ ᴀᴄᴄᴇss ꜰᴏʀ ᴛʜᴇ ɴᴇxᴛ ꜰᴜʟʟ ᴅᴀʏ.

⏳ ᴠᴀʟɪᴅ ꜰᴏʀ : {duration}</i></b>"""
    VERIFY_INVALID = '<b>‼️ ʟɪɴᴋ ᴇxᴘɪʀᴇᴅ, ᴘʟᴇᴀꜱᴇ ʀᴇǫᴜᴇꜱᴛ ᴛʜᴇ ꜰɪʟᴇ ᴀɢᴀɪɴ...</b>'
    VERIFY_USED = '<b>‼️ ᴛʜɪꜱ ʟɪɴᴋ ᴡᴀꜱ ᴀʟʀᴇᴀᴅʏ ᴜꜱᴇᴅ. ʀᴇǫᴜᴇꜱᴛ ᴛʜᴇ ꜰɪʟᴇ ᴀɢᴀɪɴ.</b>'
    VERIFY_WRONG_USER = '<b>‼️ ᴛʜɪꜱ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ʟɪɴᴋ ʙᴇʟᴏɴɢꜱ ᴛᴏ ᴀ ᴅɪꜰꜰᴇʀᴇɴᴛ ᴀᴄᴄᴏᴜɴᴛ.</b>'
    VERIFY_TOO_FAST = '<b>⏱ ᴛʜᴀᴛ ᴡᴀꜱ ᴛᴏᴏ ǫᴜɪᴄᴋ! ᴏᴘᴇɴ ᴛʜᴇ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ʟɪɴᴋ, ᴄᴏᴍᴘʟᴇᴛᴇ ᴛʜᴇ ᴘᴀɢᴇ ᴘʀᴏᴘᴇʀʟʏ, ᴛʜᴇɴ ᴛᴀᴘ ᴛʜᴇ ʟɪɴᴋ ᴀɢᴀɪɴ.</b>'
    ALERT_VERIFY_LOG = '⚠️ ɪ ᴄᴀɴɴᴏᴛ ᴡʀɪᴛᴇ ᴛᴏ ᴛʜᴇ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ʟᴏɢ ᴄʜᴀɴɴᴇʟ. ᴀᴅᴅ ᴍᴇ ᴛʜᴇʀᴇ ᴀꜱ ᴀᴅᴍɪɴ ᴀɴᴅ ᴄʜᴇᴄᴋ ᴛʜᴇ ɪᴅ.'
    HELP_USER_CMDS = '👤 ᴜꜱᴇʀ ᴄᴏᴍᴍᴀɴᴅꜱ'
    HELP_ADMIN_CMDS = '🛡 ᴀᴅᴍɪɴ ᴄᴏᴍᴍᴀɴᴅꜱ'
    VERIFIED_LOG_TEXT = """ᴜꜱᴇʀ ᴠᴇʀɪꜰɪᴇᴅ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ✓

👤 ɴᴀᴍᴇ:- {name} [ <code>{user_id}</code> ]

📆 ᴅᴀᴛᴇ:- <code>{date}</code>

#Verification_{number}_Completed"""

    # ────────── Premium plans and payment ──────────
    PLANS_HEADER = """<b>👋 ʜᴇʏ {name},

<blockquote>🎁 ᴘʀᴇᴍɪᴜᴍ ꜰᴇᴀᴛᴜʀᴇꜱ :</blockquote>

○ ɴᴏ ɴᴇᴇᴅ ᴛᴏ ᴠᴇʀɪꜰʏ
○ ɴᴏ ɴᴇᴇᴅ ᴛᴏ ᴏᴘᴇɴ ʟɪɴᴋꜱ
○ ᴅɪʀᴇᴄᴛ ꜰɪʟᴇꜱ
○ ɴᴏ ꜰᴏʀᴄᴇᴅ ᴄʜᴀɴɴᴇʟ ᴊᴏɪɴɪɴɢ
○ ᴜɴʟɪᴍɪᴛᴇᴅ ᴍᴏᴠɪᴇꜱ &amp; ꜱᴇʀɪᴇꜱ

💎 ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘʟᴀɴ → /myplan</b>"""
    BUY_TXT = """<b><blockquote>🎖️ ᴀᴠᴀɪʟᴀʙʟᴇ ᴘʟᴀɴꜱ</blockquote>

{plans}

‼️ ᴍᴜꜱᴛ ꜱᴇɴᴅ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴀꜰᴛᴇʀ ᴜᴘɪ ᴘᴀʏᴍᴇɴᴛ.</b>"""
    STARS_PAGE_TXT = """<b><blockquote>ᴘᴀʏᴍᴇɴᴛ ᴍᴇᴛʜᴏᴅ: ᴛᴇʟᴇɢʀᴀᴍ ꜱᴛᴀʀꜱ ⭐</blockquote>

ꜱᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴀᴍᴏᴜɴᴛ ᴛᴏ ʙᴜʏ ᴀ ᴘʟᴀɴ 👇</b>"""
    UPI_PAGE_TXT = """<b><blockquote>ᴘᴀʏᴍᴇɴᴛ ᴍᴇᴛʜᴏᴅ: ᴜᴘɪ</blockquote>

💳 ᴜᴘɪ ɪᴅ - {upi_id}
📷 ǫʀ ᴄᴏᴅᴇ - {qr}

💢 ᴍᴜꜱᴛ ꜱᴇɴᴅ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴀꜰᴛᴇʀ ᴘᴀʏᴍᴇɴᴛ.

‼️ ᴀꜰᴛᴇʀ ꜱᴇɴᴅɪɴɢ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴘʟᴇᴀꜱᴇ ɢɪᴠᴇ ᴜꜱ ꜱᴏᴍᴇᴛɪᴍᴇ ᴛᴏ ᴀᴅᴅ ʏᴏᴜ ɪɴ ᴘʀᴇᴍɪᴜᴍ ʟɪꜱᴛ.

{hint}</b>"""
    NOT_NOW = 'ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ'
    QR_READY = 'ꜱʜᴏᴡɴ ᴀꜰᴛᴇʀ ʏᴏᴜ ᴘɪᴄᴋ ᴀ ᴘʟᴀɴ'
    UPI_PICK_HINT = 'ᴘɪᴄᴋ ʏᴏᴜʀ ᴘʟᴀɴ 👇'
    BTN_BUY = '• ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ •'
    BTN_REFER = '• ʀᴇꜰᴇʀ ꜰʀɪᴇɴᴅꜱ'
    BTN_TRIAL = 'ꜰʀᴇᴇ ᴛʀɪᴀʟ •'
    BTN_HOME = '⇋ ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ ⇋'
    BTN_SCREENSHOT = '• ꜱᴇɴᴅ ᴘᴀʏᴍᴇɴᴛ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ •'
    PLAN_CHECK_LOG = """<b><u>🚫 ᴛʜɪꜱ ᴜꜱᴇʀ ᴛʀɪᴇᴅ ᴛᴏ ᴄʜᴇᴄᴋ /plan</u> @{bot}

- ɪᴅ - <code>{user_id}</code>
- ɴᴀᴍᴇ - {mention}</b>"""
    PREMIUM_EXPIRE_LOG = """<b>#Premium_Expire

User name: {mention}
User id: <code>{user_id}</code></b>"""
    BTN_STAR = '⭐ ꜱᴛᴀʀ'
    BTN_UPI = 'ᴜᴘɪ'
    TRIAL_DONE_ALRT = "🚸 ʏᴏᴜ'ᴠᴇ ᴀʟʀᴇᴀᴅʏ ᴄʟᴀɪᴍᴇᴅ ʏᴏᴜʀ ꜰʀᴇᴇ ᴛʀɪᴀʟ ᴏɴᴄᴇ!"
    TRIAL_ACTIVE_ALRT = 'ʏᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴀᴠᴇ ᴘʀᴇᴍɪᴜᴍ.'
    TRIAL_OK_TXT = '<b>🥳 ᴄᴏɴɢʀᴀᴛᴜʟᴀᴛɪᴏɴꜱ!\n\n🎉 ʏᴏᴜʀ ꜰʀᴇᴇ ᴛʀɪᴀʟ ɪꜱ ᴀᴄᴛɪᴠᴇ ꜰᴏʀ <u>5 ᴍɪɴᴜᴛᴇꜱ</u>.</b>'
    PLAN_LINE = '◉ {days} ᴅᴀʏꜱ - {price}'
    PLAN_PICK_TXT = """<b><blockquote>{days} ᴅᴀʏꜱ ᴘʟᴀɴ</blockquote>

ꜱᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ᴍᴇᴛʜᴏᴅ 👇</b>"""
    PREMIUM_UPI_TEXT = """<b><blockquote>ᴘᴀʏᴍᴇɴᴛ ᴍᴇᴛʜᴏᴅ: ᴜᴘɪ</blockquote>

💰 ᴀᴍᴏᴜɴᴛ - ₹{amount} ({days} ᴅᴀʏꜱ)
{upi_line}
💢 ʏᴏᴜ ᴍᴜꜱᴛ ꜱᴇɴᴅ ᴀ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ʜᴇʀᴇ ᴡɪᴛʜɪɴ 30 ᴍɪɴᴜᴛᴇꜱ ᴏꜰ ᴘᴀʏᴍᴇɴᴛ.

‼️ ᴀꜰᴛᴇʀ ꜱᴇɴᴅɪɴɢ ᴛʜᴇ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ, ᴘʟᴇᴀꜱᴇ ɢɪᴠᴇ ᴜꜱ ꜱᴏᴍᴇ ᴛɪᴍᴇ ᴛᴏ ᴀᴅᴅ ʏᴏᴜ ᴛᴏ ᴛʜᴇ ᴘʀᴇᴍɪᴜᴍ ʟɪꜱᴛ.</b>"""
    UPI_ID_LINE = """💳 ᴜᴘɪ ɪᴅ - <code>{upi_id}</code>
"""
    STARS_OFF_ALRT = "ꜱᴛᴀʀꜱ ᴀʀᴇɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ꜰᴏʀ ᴛʜɪꜱ ᴘʟᴀɴ."
    STARS_TITLE = 'ᴘʀᴇᴍɪᴜᴍ · {days} ᴅᴀʏꜱ'
    STARS_DESC = 'ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ ꜰᴏʀ {days} ᴅᴀʏꜱ.'
    STARS_FAILED_TXT = "<b>⚠️ ɪ ᴄᴏᴜʟᴅɴ'ᴛ ꜱᴛᴀʀᴛ ᴛʜᴀᴛ ᴘᴀʏᴍᴇɴᴛ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ.</b>"
    STARS_PLAN_GONE = 'ᴛʜɪꜱ ᴘʟᴀɴ ɪꜱ ɴᴏ ʟᴏɴɢᴇʀ ᴀᴠᴀɪʟᴀʙʟᴇ.'
    STARS_THANKS_TXT = '<b>🎉 ᴛʜᴀɴᴋ ʏᴏᴜ! ᴘʀᴇᴍɪᴜᴍ ɪꜱ ᴀᴄᴛɪᴠᴇ ᴜɴᴛɪʟ <code>{until}</code></b>'
    PREMIUM_OFF_TXT = "<b>ᴘʀᴇᴍɪᴜᴍ ɪꜱɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.</b>"
    MYPLAN_ACTIVE = """<b>💎 ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ ɪꜱ ᴀᴄᴛɪᴠᴇ ✅

⌛ ᴇxᴘɪʀᴇꜱ : <code>{until}</code></b>"""
    MYPLAN_NONE = """<b>😌 ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴀɴ ᴀᴄᴛɪᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ.

ᴄʟɪᴄᴋ ᴏɴ /plan ᴛᴏ ᴄʜᴇᴄᴋ ᴏᴜʀ ᴘʟᴀɴꜱ.</b>"""
    PROOF_FAILED_TXT = "<b>⚠️ ɪ ᴄᴏᴜʟᴅɴ'ᴛ ᴘᴀꜱꜱ ʏᴏᴜʀ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴏɴ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ꜱʜᴏʀᴛʟʏ.</b>"
    PROOF_RECEIVED_TXT = '<b>✅ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ʀᴇᴄᴇɪᴠᴇᴅ. ᴘʟᴇᴀꜱᴇ ɢɪᴠᴇ ᴜꜱ ꜱᴏᴍᴇ ᴛɪᴍᴇ ᴛᴏ ᴀᴅᴅ ʏᴏᴜ ᴛᴏ ᴛʜᴇ ᴘʀᴇᴍɪᴜᴍ ʟɪꜱᴛ.</b>'
    PAYMENT_APPROVED_TXT = """<b>🎉 ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ!

💎 ᴘʀᴇᴍɪᴜᴍ ɪꜱ ᴀᴄᴛɪᴠᴇ ᴜɴᴛɪʟ <code>{until}</code></b>"""
    PAYMENT_REJECTED_TXT = "<b>❌ ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ᴄᴏᴜʟᴅɴ'ᴛ ʙᴇ ᴠᴇʀɪꜰɪᴇᴅ. ɪꜰ ʏᴏᴜ ᴘᴀɪᴅ, ᴜꜱᴇ /paysupport.</b>"
    PAYSUPPORT_TXT = """<b>💬 ᴘᴀʏᴍᴇɴᴛ ʜᴇʟᴘ

ɪꜰ ᴀ ᴘᴀʏᴍᴇɴᴛ ᴅɪᴅɴ'ᴛ ᴀᴄᴛɪᴠᴀᴛᴇ ᴏʀ ʏᴏᴜ ɴᴇᴇᴅ ᴀ ʀᴇꜰᴜɴᴅ, ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴏᴡɴᴇʀ ᴡɪᴛʜ ᴛʜᴇ ᴛɪᴍᴇ ᴏꜰ ᴘᴀʏᴍᴇɴᴛ ᴀɴᴅ ʏᴏᴜʀ ɪᴅ : <code>{user_id}</code></b>"""
    PREMIUM_END_TEXT = """<b>ʜᴇʏ {name},</b>

<b>ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇss ʜᴀs ʙᴇᴇɴ ʀᴇᴍᴏᴠᴇᴅ.</b>  
<b>ᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴜsɪɴɢ ᴏᴜʀ sᴇʀᴠɪᴄᴇ 😊</b>  
<b>ᴄʟɪᴄᴋ ᴏɴ /plan ᴛᴏ ᴄʜᴇᴄᴋ ᴏᴜʀ ᴏᴛʜᴇʀ ᴘʟᴀɴs.</b>"""
    PREMIUM_REMINDER_TXT = """<b>⏰ ʜᴇʏ,

ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ ᴇxᴘɪʀᴇꜱ ɪɴ <code>{left}</code>.
ᴄʟɪᴄᴋ ᴏɴ /plan ᴛᴏ ʀᴇɴᴇᴡ ɪᴛ.</b>"""

    # ────────── Referrals and redeem codes ──────────
    REFER_TXT = """<b>ʜᴇʏ, ʏᴏᴜʀ ʀᴇꜰᴇʀʀᴀʟ ʟɪɴᴋ:

<code>{link}</code>

<blockquote>sʜᴀʀᴇ ᴛʜɪs ʟɪɴᴋ ᴡɪᴛʜ ʏᴏᴜʀ ғʀɪᴇɴᴅs. ꜰᴏʀ ᴇᴠᴇʀʏ {target} ɴᴇᴡ ᴜꜱᴇʀꜱ ᴡʜᴏ ᴊᴏɪɴ, ʏᴏᴜ ɢᴇᴛ {days} ᴅᴀʏꜱ ᴏꜰ ᴘʀᴇᴍɪᴜᴍ.</blockquote>

» ʀᴇꜰᴇʀʀᴀʟꜱ ꜱᴏ ꜰᴀʀ - {count}
» ɴᴇxᴛ ʀᴇᴡᴀʀᴅ ᴀᴛ - {next}</b>"""
    REFER_REWARD_TXT = """<b>🎉 ᴄᴏɴɢʀᴀᴛᴜʟᴀᴛɪᴏɴꜱ! ʏᴏᴜ ʀᴇᴀᴄʜᴇᴅ {total} ʀᴇꜰᴇʀʀᴀʟꜱ.
+{days} ᴅᴀʏꜱ ᴏꜰ ᴘʀᴇᴍɪᴜᴍ (ᴜɴᴛɪʟ <code>{until}</code>)</b>"""
    REFER_OFF_TXT = "<b>ʀᴇꜰᴇʀʀᴀʟꜱ ᴀʀᴇɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.</b>"
    REDEEM_OFF_TXT = "<b>ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇꜱ ᴀʀᴇɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.</b>"
    REDEEM_USAGE = 'ᴜꜱᴀɢᴇ : /redeem <code>CODE</code>'
    REDEEM_LIMIT_TXT = '<b>‼️ ᴛᴏᴏ ᴍᴀɴʏ ᴡʀᴏɴɢ ᴄᴏᴅᴇꜱ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ɪɴ ᴀ ꜰᴇᴡ ᴍɪɴᴜᴛᴇꜱ.</b>'
    REDEEM_BAD_TXT = "<b>❌ ᴛʜᴀᴛ ᴄᴏᴅᴇ ɪꜱɴ'ᴛ ᴠᴀʟɪᴅ, ᴏʀ ɪᴛ ᴡᴀꜱ ᴀʟʀᴇᴀᴅʏ ᴜꜱᴇᴅ.</b>"
    REDEEM_OK_TXT = '<b>🎉 ʀᴇᴅᴇᴇᴍᴇᴅ! ᴘʀᴇᴍɪᴜᴍ ɪꜱ ᴀᴄᴛɪᴠᴇ ᴜɴᴛɪʟ <code>{until}</code></b>'

    # ────────── Latest, top and releases lists ──────────
    TOP_HEADER = '⭐ <b>ᴛᴏᴘ ꜱᴇᴀʀᴄʜɪɴɢ</b> — ᴛʜɪꜱ ᴡᴇᴇᴋ'
    TOP_MOVIES = '🎬 ᴍᴏᴠɪᴇꜱ'
    TOP_SERIES = '📺 ᴡᴇʙ ꜱᴇʀɪᴇꜱ'
    NOTHING_YET = 'ɴᴏᴛʜɪɴɢ ʏᴇᴛ'
    TOP_N_HEADER = """<b>🔥 ᴛᴏᴘ {count} {kind} — {period}</b>
<i>ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ᴛɪᴛʟᴇ ᴛᴏ ɢᴇᴛ ɪᴛ</i>"""
    LATEST_HEADER = """<b>🎬 ʜᴇʀᴇ ᴀʀᴇ ᴛʜᴇ ʀᴇᴄᴇɴᴛʟʏ ᴜᴘʟᴏᴀᴅᴇᴅ {kind}</b>
<i>ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ᴛɪᴛʟᴇ ᴛᴏ ɢᴇᴛ ɪᴛ</i>"""
    LIST_ENTRY = '{n}. {mark}<a href="{url}">{title}</a>'
    LIST_LANGS = '<blockquote>🎙 {langs}</blockquote>'
    PERIOD_DAILY = 'ʟᴀꜱᴛ 24 ʜᴏᴜʀꜱ'
    PERIOD_WEEKLY = 'ᴛʜɪꜱ ᴡᴇᴇᴋ'
    PERIOD_MONTHLY = 'ᴛʜɪꜱ ᴍᴏɴᴛʜ'
    KIND_MOVIES = 'ᴍᴏᴠɪᴇꜱ'
    KIND_SERIES = 'ꜱᴇʀɪᴇꜱ'
    NO_UPLOADS = 'ɴᴏ ᴜᴘʟᴏᴀᴅꜱ ɪɴ ᴛʜᴀᴛ ᴘᴇʀɪᴏᴅ ʏᴇᴛ.'
    RELEASES_HEAD = """<b>{icon} ɴᴇᴡ {kind}</b>
<i>ᴛᴀᴘ ᴀ ᴛɪᴛʟᴇ ᴛᴏ ɢᴇᴛ ɪᴛ, ᴏʀ ᴛᴏ ʀᴇǫᴜᴇꜱᴛ ɪᴛ</i>
<blockquote>{filters}</blockquote>"""
    RELEASES_DOWN = "ᴛᴍᴅʙ ɪꜱɴ'ᴛ ʀᴇᴀᴄʜᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ. ᴛʀʏ ᴀɢᴀɪɴ ꜱʜᴏʀᴛʟʏ."
    RELEASES_NONE = 'ɴᴏ ʀᴇʟᴇᴀꜱᴇꜱ ᴍᴀᴛᴄʜ ᴛʜᴇꜱᴇ ꜰɪʟᴛᴇʀꜱ.'
    RELEASES_HAVE_KEY = '✅ ɪɴ ʟɪʙʀᴀʀʏ · ➕ ᴛᴀᴘ ᴛᴏ ʀᴇǫᴜᴇꜱᴛ'
    RELEASES_NEED_KEY = 'ʀᴇʟᴇᴀꜱᴇꜱ ɴᴇᴇᴅ ᴀ TMDB_API_KEY.'
    RELEASES_NOT_YOURS = "ᴛʜɪꜱ ɪꜱɴ'ᴛ ʏᴏᴜʀ ʟɪꜱᴛ. ꜱᴇɴᴅ /releases ꜰᴏʀ ʏᴏᴜʀ ᴏᴡɴ."
    RELEASES_EXPIRED = 'ᴛʜɪꜱ ʟɪꜱᴛ ᴇxᴘɪʀᴇᴅ. ꜱᴇɴᴅ /releases ᴀɢᴀɪɴ.'
    PICK_GENRE_TXT = '<b>🎭 ᴘɪᴄᴋ ᴀ ɢᴇɴʀᴇ 👇</b>'
    REL_TODAY = 'ᴛᴏᴅᴀʏ'
    REL_WEEK = 'ᴛʜɪꜱ ᴡᴇᴇᴋ'
    REL_MONTH = 'ᴛʜɪꜱ ᴍᴏɴᴛʜ'

    # ────────── IMDb cards ──────────
    IMDB_NEED_KEY = 'ᴛʜɪꜱ ɴᴇᴇᴅꜱ ᴀ TMDB_API_KEY.'
    IMDB_USAGE = 'ᴜꜱᴀɢᴇ : /imdb <code>title [year]</code>'
    IMDB_NOTHING = '<b>😌 ɴᴏᴛʜɪɴɢ ꜰᴏᴜɴᴅ ꜰᴏʀ ᴛʜᴀᴛ ᴛɪᴛʟᴇ.</b>'
    IMDB_NO_DETAILS = "<b>❌ ᴛᴍᴅʙ ᴄᴏᴜʟᴅɴ'ᴛ ɢɪᴠᴇ ᴅᴇᴛᴀɪʟꜱ ꜰᴏʀ ᴛʜᴀᴛ ᴛɪᴛʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.</b>"
    IMDB_EXPIRED = 'ᴛʜɪꜱ ʟɪꜱᴛ ᴇxᴘɪʀᴇᴅ. ꜱᴇɴᴅ /imdb ᴀɢᴀɪɴ.'
    IMDB_AGAIN = 'ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ /imdb ᴀɢᴀɪɴ.'
    IMDB_TITLE = '🎬 <b>{title}</b>'
    IMDB_RATING = 'ʀᴀᴛɪɴɢ : {value}'
    IMDB_GENRE = 'ɢᴇɴʀᴇ : {value}'
    IMDB_RUNTIME = 'ʀᴜɴᴛɪᴍᴇ : {value} ᴍɪɴ'
    IMDB_RATED = 'ʀᴀᴛᴇᴅ : {value}'
    IMDB_AUDIO = 'ᴀᴜᴅɪᴏ : {value}'
    IMDB_SEASONS = 'ꜱᴇᴀꜱᴏɴꜱ : {seasons} · ᴇᴘɪꜱᴏᴅᴇꜱ : {episodes}'
    IMDB_DIRECTOR = 'ᴅɪʀᴇᴄᴛᴏʀ : {value}'
    IMDB_CREATOR = 'ᴄʀᴇᴀᴛᴏʀ : {value}'
    IMDB_CAST = 'ᴄᴀꜱᴛ : {value}'

    # ────────── Update channel posts ──────────
    UPDATE_HEADER = '<b>📥 New {tag} Added!</b>'
    UPDATE_TITLE = '✨ ᴛɪᴛʟᴇ : <code>{title}</code>'
    UPDATE_GENRES = '🎭 ɢᴇɴʀᴇs : <b>{value}</b>'
    UPDATE_OTT = '📺 ᴏᴛᴛ : <b>{value}</b>'
    UPDATE_QUALITY = '🎞️ ǫᴜᴀʟɪᴛʏ : <b>{value}</b>'
    UPDATE_AUDIO = '🎧 ᴀᴜᴅɪᴏ : <b>{value}</b>'
    UPDATE_RATING = '🔥 ʀᴀᴛɪɴɢ : <b>{value}</b>'
    UPDATE_NEW = '🆕 ɴᴇᴡ : <b>{value}</b>'
    UPDATE_AVAILABLE = '📚 ᴀᴠᴀɪʟᴀʙʟᴇ : <b>{value}</b>'

    # ────────── Maintenance and bans ──────────
    MAINTENANCE_TXT = """<b>🛑 ꜱᴇʀᴠɪᴄᴇ ᴜɴᴅᴇʀ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ 🛑</b>

<b>ʜᴇʏ {name}, ᴡᴇ ᴀʀᴇ ᴄᴜʀʀᴇɴᴛʟʏ ᴜᴘᴅᴀᴛɪɴɢ ᴏᴜʀ ꜱʏꜱᴛᴇᴍꜱ ᴛᴏ ꜱᴇʀᴠᴇ ʏᴏᴜ ʙᴇᴛᴛᴇʀ. ᴛʜᴇ ꜱᴇʀᴠɪᴄᴇ ɪꜱ ᴛᴇᴍᴘᴏʀᴀʀɪʟʏ ᴅɪꜱᴀʙʟᴇᴅ.</b>

<blockquote>ᴛʜᴇ ꜱᴇʀᴠɪᴄᴇ ɪꜱ ᴄᴜʀʀᴇɴᴛʟʏ ᴜɴᴅᴇʀ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ. 😊</blockquote>"""
    BANNED_TXT = '<b>🚫 ʏᴏᴜ ᴀʀᴇ ʙᴀɴɴᴇᴅ ꜰʀᴏᴍ ᴜꜱɪɴɢ ᴛʜɪꜱ ʙᴏᴛ.</b>'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 3 — HELP MENU AND /admin_cmds
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Modules, titles and tabs ──────────
    HELP_SECTIONS = {
        'find': '🔎 ꜱᴇᴀʀᴄʜ ᴀɴᴅ ᴅɪꜱᴄᴏᴠᴇʀʏ',
        'account': '👤 ᴀᴄᴄᴏᴜɴᴛ',
        'group': '👥 ɢʀᴏᴜᴘ ᴛᴏᴏʟꜱ',
        'people': '🛡 ᴜꜱᴇʀꜱ ᴀɴᴅ ᴄʜᴀᴛꜱ',
        'library': '📂 ʟɪʙʀᴀʀʏ',
        'system': '⚙️ ꜱʏꜱᴛᴇᴍ',
        'premium': '💎 ᴘʀᴇᴍɪᴜᴍ',
    }
    HELP_MODULES = (
        # key, section, who can see it, button, title, summary, commands, details
        ('search', 'find', 'user', 'Sᴇᴀʀᴄʜ',
         'ʜᴏᴡ ᴛᴏ ꜱᴇᴀʀᴄʜ',
         'ꜱᴇɴᴅ ᴀ ᴍᴏᴠɪᴇ ᴏʀ ꜱᴇʀɪᴇꜱ ɴᴀᴍᴇ ɪɴ ᴛʜᴇ ɢʀᴏᴜᴘ ᴏʀ ʜᴇʀᴇ.',
         (),
         HELP_TXT),
        ('request', 'find', 'user', 'Rᴇǫᴜᴇꜱᴛ',
         'ʀᴇǫᴜᴇꜱᴛꜱ',
         'ᴀꜱᴋ ꜰᴏʀ ᴀ ᴛɪᴛʟᴇ ᴛʜᴀᴛ ɪꜱ ɴᴏᴛ ɪɴ ᴛʜᴇ ʟɪʙʀᴀʀʏ ʏᴇᴛ. ʏᴏᴜ ɢᴇᴛ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡʜᴇɴ ɪᴛ ᴀʀʀɪᴠᴇꜱ.',
         (('/request', 'ꜱᴇɴᴅ ɪᴛ ᴡɪᴛʜ ᴛʜᴇ ᴛɪᴛʟᴇ, ʏᴇᴀʀ ᴀɴᴅ ʟᴀɴɢᴜᴀɢᴇ'), ),
         'ᴀ ꜱᴇᴀʀᴄʜ ᴡɪᴛʜ ɴᴏ ʀᴇꜱᴜʟᴛ ᴀʟꜱᴏ ᴏꜰꜰᴇʀꜱ ᴀ ʀᴇǫᴜᴇꜱᴛ ʙᴜᴛᴛᴏɴ.'),
        ('discover', 'find', 'user', 'Lᴀᴛᴇꜱᴛ & Tᴏᴘ',
         'ʟᴀᴛᴇꜱᴛ ᴀɴᴅ ᴛᴏᴘ ʟɪꜱᴛꜱ',
         'ꜱᴇᴇ ᴡʜᴀᴛ ᴡᴀꜱ ᴀᴅᴅᴇᴅ ʀᴇᴄᴇɴᴛʟʏ ᴀɴᴅ ᴡʜᴀᴛ ᴘᴇᴏᴘʟᴇ ᴅᴏᴡɴʟᴏᴀᴅ ᴛʜᴇ ᴍᴏꜱᴛ. ᴛᴀᴘ ᴀ ᴛɪᴛʟᴇ ᴛᴏ ɢᴇᴛ ɪᴛ.',
         (('/latest', 'ʀᴇᴄᴇɴᴛʟʏ ᴀᴅᴅᴇᴅ ᴍᴏᴠɪᴇꜱ'), ('/latestseries', 'ʀᴇᴄᴇɴᴛʟʏ ᴀᴅᴅᴇᴅ ꜱᴇʀɪᴇꜱ'), ('/top', 'ᴛᴏᴘ ᴍᴏᴠɪᴇꜱ: ᴅᴀʏ, ᴡᴇᴇᴋ ᴏʀ ᴍᴏɴᴛʜ'), ('/topseries', 'ᴛᴏᴘ ꜱᴇʀɪᴇꜱ'), ),
         ''),
        ('releases', 'find', 'user', 'Rᴇʟᴇᴀꜱᴇꜱ',
         'ɴᴇᴡ ʀᴇʟᴇᴀꜱᴇꜱ',
         'ʀᴇᴄᴇɴᴛ ʀᴇʟᴇᴀꜱᴇꜱ ᴡɪᴛʜ ꜰɪʟᴛᴇʀꜱ ꜰᴏʀ ʀᴇɢɪᴏɴ, ʟᴀɴɢᴜᴀɢᴇ, ɢᴇɴʀᴇ ᴀɴᴅ ᴘᴇʀɪᴏᴅ.',
         (('/releases', 'ᴏᴘᴇɴ ᴛʜᴇ ʟɪꜱᴛ'), ),
         'ᴇxᴀᴍᴘʟᴇ: <code>/releases series hindi month</code>'),
        ('imdb', 'find', 'user', 'IMDʙ',
         'ᴛɪᴛʟᴇ ᴅᴇᴛᴀɪʟꜱ',
         'ᴘᴏꜱᴛᴇʀ, ʀᴀᴛɪɴɢ, ᴄᴀꜱᴛ ᴀɴᴅ ᴘʟᴏᴛ ᴏꜰ ᴀ ᴛɪᴛʟᴇ.',
         (('/imdb', 'ꜱᴇɴᴅ ɪᴛ ᴡɪᴛʜ ᴛʜᴇ ᴛɪᴛʟᴇ ᴀɴᴅ ʏᴇᴀʀ'), ),
         ''),
        ('premium', 'premium', 'user', 'Pʀᴇᴍɪᴜᴍ',
         'ᴘʀᴇᴍɪᴜᴍ',
         'ꜱᴋɪᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ᴀɴᴅ ᴀᴅꜱ ᴀɴᴅ ɢᴇᴛ ꜰɪʟᴇꜱ ᴅɪʀᴇᴄᴛʟʏ.',
         (('/plan', 'ꜱᴇᴇ ᴛʜᴇ ᴘʟᴀɴꜱ'), ('/premium', 'ꜱᴀᴍᴇ ᴀꜱ /plan'), ('/myplan', 'ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘʟᴀɴ'), ('/paysupport', 'ʜᴇʟᴘ ᴡɪᴛʜ ᴀ ᴘᴀʏᴍᴇɴᴛ'), ('/redeem', 'ᴜꜱᴇ ᴀ ᴘʀᴇᴍɪᴜᴍ ᴄᴏᴅᴇ'), ),
         ''),
        ('refer', 'premium', 'user', 'Rᴇꜰᴇʀ',
         'ʀᴇꜰᴇʀʀᴀʟꜱ',
         'ɪɴᴠɪᴛᴇ ꜰʀɪᴇɴᴅꜱ ᴀɴᴅ ᴇᴀʀɴ ᴘʀᴇᴍɪᴜᴍ ᴅᴀʏꜱ.',
         (('/refer', 'ɢᴇᴛ ʏᴏᴜʀ ɪɴᴠɪᴛᴇ ʟɪɴᴋ'), ),
         ''),
        ('start', 'account', 'user', 'Bᴀꜱɪᴄꜱ',
         'ʙᴀꜱɪᴄ ᴄᴏᴍᴍᴀɴᴅꜱ',
         'ᴛʜᴇ ᴍᴀɪɴ ᴍᴇɴᴜ ᴏꜰ ᴛʜᴇ ʙᴏᴛ.',
         (('/start', 'ᴏᴘᴇɴ ᴛʜᴇ ᴍᴀɪɴ ᴍᴇɴᴜ'), ('/help', 'ᴛʜɪꜱ ʜᴇʟᴘ ᴍᴇɴᴜ'), ('/about', 'ᴀʙᴏᴜᴛ ᴛʜᴇ ʙᴏᴛ ᴀɴᴅ ɪᴛꜱ ᴏᴡɴᴇʀ'), ),
         ''),
        ('settings', 'group', 'group', 'Sᴇᴛᴛɪɴɢꜱ',
         'ɢʀᴏᴜᴘ ꜱᴇᴛᴛɪɴɢꜱ',
         'ᴄʜᴀɴɢᴇ ʜᴏᴡ ᴛʜᴇ ʙᴏᴛ ʙᴇʜᴀᴠᴇꜱ ɪɴ ʏᴏᴜʀ ɢʀᴏᴜᴘ. ɢʀᴏᴜᴘ ᴀᴅᴍɪɴꜱ ᴏɴʟʏ.',
         (('/settings', 'ᴀᴜᴛᴏ ꜰɪʟᴛᴇʀ, ʀᴇꜱᴜʟᴛ ʟᴀʏᴏᴜᴛ, ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ ᴀɴᴅ ᴛᴏᴘ 10 ᴘᴏꜱᴛꜱ'), ),
         'ʀᴇꜱᴜʟᴛ ʟᴀʏᴏᴜᴛ ᴄᴀɴ ʙᴇ ɴᴜᴍʙᴇʀ ʙᴜᴛᴛᴏɴꜱ, ᴏɴᴇ ʙᴜᴛᴛᴏɴ ᴘᴇʀ ꜰɪʟᴇ, ᴏʀ ʟɪɴᴋᴇᴅ ꜰɪʟᴇ ɴᴀᴍᴇꜱ.'),
        ('filters', 'group', 'group', 'Fɪʟᴛᴇʀꜱ',
         'ᴋᴇʏᴡᴏʀᴅ ꜰɪʟᴛᴇʀꜱ',
         'ʀᴇᴘʟʏ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴡʜᴇɴ ꜱᴏᴍᴇᴏɴᴇ ꜱᴇɴᴅꜱ ᴀ ᴋᴇʏᴡᴏʀᴅ.',
         (('/filter', 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ ɪᴛ ᴀɴᴅ ᴀ ᴋᴇʏᴡᴏʀᴅ'), ('/filters', 'ʟɪꜱᴛ ᴛʜᴇ ꜰɪʟᴛᴇʀꜱ'), ('/stop', 'ʀᴇᴍᴏᴠᴇ ᴏɴᴇ ꜰɪʟᴛᴇʀ'), ('/stopall', 'ʀᴇᴍᴏᴠᴇ ᴇᴠᴇʀʏ ꜰɪʟᴛᴇʀ'), ),
         ''),
        ('users', 'people', 'admin', 'Uꜱᴇʀꜱ',
         'ᴜꜱᴇʀꜱ',
         'ꜱᴇᴇ ᴀɴᴅ ᴍᴀɴᴀɢᴇ ᴛʜᴇ ᴘᴇᴏᴘʟᴇ ᴜꜱɪɴɢ ᴛʜᴇ ʙᴏᴛ.',
         (('/users', 'ᴄᴏᴜɴᴛꜱ, ᴀᴅᴅ ᴇxᴘᴏʀᴛ ꜰᴏʀ ᴛʜᴇ ꜰᴜʟʟ ʟɪꜱᴛ'), ('/ban', 'ʙᴀɴ ᴀ ᴜꜱᴇʀ, ʀᴇᴀꜱᴏɴ ᴏᴘᴛɪᴏɴᴀʟ'), ('/unban', 'ᴜɴʙᴀɴ ᴀ ᴜꜱᴇʀ'), ('/bannedusers', 'ʟɪꜱᴛ ʙᴀɴɴᴇᴅ ᴜꜱᴇʀꜱ'), ),
         ''),
        ('chats', 'people', 'admin', 'Cʜᴀᴛꜱ',
         'ɢʀᴏᴜᴘꜱ',
         'ᴀᴘᴘʀᴏᴠᴇ ᴏʀ ᴅɪꜱᴀʙʟᴇ ᴛʜᴇ ɢʀᴏᴜᴘꜱ ᴛʜᴀᴛ ᴜꜱᴇ ᴛʜᴇ ʙᴏᴛ.',
         (('/chats', 'ʟɪꜱᴛ ɢʀᴏᴜᴘꜱ, ᴀᴅᴅ ᴇxᴘᴏʀᴛ ꜰᴏʀ ᴀ ꜰɪʟᴇ'), ('/approve', 'ᴀᴘᴘʀᴏᴠᴇ ᴀ ɢʀᴏᴜᴘ'), ('/disable', 'ᴅɪꜱᴀʙʟᴇ ᴀ ɢʀᴏᴜᴘ'), ),
         ''),
        ('broadcast', 'people', 'admin', 'Bʀᴏᴀᴅᴄᴀꜱᴛ',
         'ʙʀᴏᴀᴅᴄᴀꜱᴛ',
         'ꜱᴇɴᴅ ᴏɴᴇ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ᴜꜱᴇʀꜱ ᴏʀ ɢʀᴏᴜᴘꜱ.',
         (('/broadcast', 'ʀᴇᴘʟʏ ᴡɪᴛʜ ɪᴛ: ᴜꜱᴇʀꜱ, ᴘʀᴇᴍɪᴜᴍ, ɢʀᴏᴜᴘꜱ ᴏʀ ᴀʟʟ, ᴘʟᴜꜱ ᴘɪɴ'), ('/broadcast_cancel', 'ꜱᴛᴏᴘ ɪᴛ'), ),
         ''),
        ('send', 'people', 'admin', 'Sᴇɴᴅ',
         'ᴍᴇꜱꜱᴀɢᴇ ᴏɴᴇ ᴜꜱᴇʀ',
         'ꜱᴇɴᴅ ᴀɴʏ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ᴏɴᴇ ᴜꜱᴇʀ ᴏꜰ ᴛʜᴇ ʙᴏᴛ.',
         (('/send', 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ ɪᴛ ᴀɴᴅ ᴛʜᴇ ᴜꜱᴇʀ ɪᴅ'), ),
         ''),
        ('premiumadmin', 'premium', 'admin', 'Pʀᴇᴍɪᴜᴍ',
         'ᴘʀᴇᴍɪᴜᴍ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ',
         'ɢɪᴠᴇ, ʀᴇᴍᴏᴠᴇ ᴀɴᴅ ꜱᴇʟʟ ᴘʀᴇᴍɪᴜᴍ.',
         (('/addpremium', 'ᴜꜱᴇʀ ɪᴅ ᴀɴᴅ ᴅᴀʏꜱ'), ('/removepremium', 'ᴜꜱᴇʀ ɪᴅ'), ('/premiumusers', 'ʟɪꜱᴛ ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀꜱ'), ('/gencode', 'ᴄʀᴇᴀᴛᴇ ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇꜱ'), ('/setqr', 'ꜱᴇᴛ ᴛʜᴇ ᴜᴘɪ ǫʀ ɪᴍᴀɢᴇ'), ('/refund', 'ʀᴇꜰᴜɴᴅ ᴛʜᴇ ʟᴀꜱᴛ ꜱᴛᴀʀꜱ ᴘᴀʏᴍᴇɴᴛ'), ),
         ''),
        ('index', 'library', 'admin', 'Iɴᴅᴇxɪɴɢ',
         'ɪɴᴅᴇxɪɴɢ',
         'ᴀᴅᴅ ꜰɪʟᴇꜱ ᴛᴏ ᴛʜᴇ ʟɪʙʀᴀʀʏ. ʏᴏᴜ ᴄᴀɴ ᴀʟꜱᴏ ꜰᴏʀᴡᴀʀᴅ ᴛʜᴇ ɴᴇᴡᴇꜱᴛ ᴘᴏꜱᴛ ᴏꜰ ᴀ ᴄʜᴀɴɴᴇʟ ᴛᴏ ᴛʜᴇ ʙᴏᴛ.',
         (('/connect', 'ᴀᴜᴛᴏ ɪɴᴅᴇx ᴀ ꜱᴛᴏʀᴀɢᴇ ᴄʜᴀɴɴᴇʟ'), ('/disconnect', 'ꜱᴛᴏᴘ ᴀᴜᴛᴏ ɪɴᴅᴇxɪɴɢ'), ('/channels', 'ʟɪꜱᴛ ꜱᴛᴏʀᴀɢᴇ ᴄʜᴀɴɴᴇʟꜱ'), ('/index', 'ɪɴᴅᴇx ᴏʟᴅ ᴘᴏꜱᴛꜱ'), ('/index_cancel', 'ꜱᴛᴏᴘ ɪɴᴅᴇxɪɴɢ'), ('/setskip', 'ꜱᴋɪᴘ ᴘᴏꜱᴛꜱ ᴜᴘ ᴛᴏ ᴛʜɪꜱ ɪᴅ'), ),
         ''),
        ('updates', 'library', 'admin', 'Uᴘᴅᴀᴛᴇꜱ',
         'ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ ʀᴏᴜᴛᴇꜱ',
         'ᴘᴏꜱᴛ ɴᴇᴡ ᴛɪᴛʟᴇꜱ ᴛᴏ ʏᴏᴜʀ ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟꜱ.',
         (('/route', 'ᴀᴅᴅ ᴏʀ ʀᴇᴍᴏᴠᴇ ᴀ ʀᴏᴜᴛᴇ'), ('/routes', 'ʟɪꜱᴛ ʀᴏᴜᴛᴇꜱ'), ),
         ''),
        ('delete', 'library', 'admin', 'Dᴇʟᴇᴛᴇ',
         'ᴅᴇʟᴇᴛᴇ ᴀɴᴅ ᴄʟᴇᴀɴᴜᴘ',
         'ʀᴇᴍᴏᴠᴇ ꜰɪʟᴇꜱ ꜰʀᴏᴍ ᴛʜᴇ ɪɴᴅᴇx. ᴄʜᴀɴɴᴇʟ ᴘᴏꜱᴛꜱ ᴀʀᴇ ɴᴇᴠᴇʀ ᴅᴇʟᴇᴛᴇᴅ.',
         (('/delete', 'ʙʏ ᴋᴇʏᴡᴏʀᴅꜱ, ᴏʀ ʀᴇᴘʟʏ ᴛᴏ ᴀ ꜰɪʟᴇ'), ('/purge', 'ᴇᴠᴇʀʏᴛʜɪɴɢ ꜰʀᴏᴍ ᴏɴᴇ ᴄʜᴀɴɴᴇʟ'), ('/cleanup', 'ᴘʀᴇᴠɪᴇᴡ ᴏʀ ʀᴜɴ: ʟᴏᴡ ǫᴜᴀʟɪᴛʏ ᴀɴᴅ ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ'), ),
         ''),
        ('words', 'library', 'admin', 'Jᴜɴᴋ ᴡᴏʀᴅꜱ',
         'ᴊᴜɴᴋ ᴡᴏʀᴅꜱ',
         'ʀᴇᴍᴏᴠᴇ ᴜɴᴡᴀɴᴛᴇᴅ ᴛᴀɢꜱ ꜰʀᴏᴍ ꜰɪʟᴇ ɴᴀᴍᴇꜱ.',
         (('/badword', 'ᴀᴅᴅ, ʀᴇᴍᴏᴠᴇ ᴏʀ ᴛᴇꜱᴛ'), ('/badwords', 'ᴀᴘᴘʀᴏᴠᴇᴅ ᴀɴᴅ ᴘᴇɴᴅɪɴɢ ᴡᴏʀᴅꜱ'), ('/reclean', 'ᴄʟᴇᴀɴ ᴇᴠᴇʀʏ ꜱᴛᴏʀᴇᴅ ɴᴀᴍᴇ ᴀɢᴀɪɴ'), ('/badword approveall', 'ᴀᴘᴘʀᴏᴠᴇ ᴀʟʟ ᴘᴇɴᴅɪɴɢ'), ('/badword clearpending', 'ᴇᴍᴘᴛʏ ᴘᴇɴᴅɪɴɢ ʟɪꜱᴛ'), ),
         ''),
        ('posters', 'library', 'admin', 'Pᴏꜱᴛᴇʀꜱ',
         'ᴘᴏꜱᴛᴇʀꜱ',
         'ꜰɪx ᴏʀ ʀᴇᴘʟᴀᴄᴇ ᴛʜᴇ ᴘᴏꜱᴛᴇʀ ᴏꜰ ᴀ ᴛɪᴛʟᴇ.',
         (('/setposter', 'ᴜꜱᴇ ʏᴏᴜʀ ᴏᴡɴ ɪᴍᴀɢᴇ'), ('/noposter', 'ʙʟᴏᴄᴋ ᴛʜᴇ ᴛᴍᴅʙ ɪᴍᴀɢᴇ'), ('/delposter', 'ʀᴇᴍᴏᴠᴇ ᴛʜᴇ ᴏᴠᴇʀʀɪᴅᴇ'), ('/tmdb', 'ᴄʜᴏᴏꜱᴇ ᴛʜᴇ ᴄᴏʀʀᴇᴄᴛ ᴛᴍᴅʙ ᴇɴᴛʀʏ'), ('/setdefaultposter', 'ꜰᴀʟʟʙᴀᴄᴋ ɪᴍᴀɢᴇ'), ),
         ''),
        ('demand', 'library', 'admin', 'Dᴇᴍᴀɴᴅ',
         'ʀᴇǫᴜᴇꜱᴛꜱ ᴀɴᴅ ᴀʟɪᴀꜱᴇꜱ',
         'ꜱᴇᴇ ᴡʜᴀᴛ ᴘᴇᴏᴘʟᴇ ᴡᴀɴᴛ ᴀɴᴅ ᴛᴇᴀᴄʜ ᴛʜᴇ ʙᴏᴛ ᴏᴛʜᴇʀ ɴᴀᴍᴇꜱ.',
         (('/requests', 'ᴍᴏꜱᴛ ᴡᴀɴᴛᴇᴅ ᴛɪᴛʟᴇꜱ'), ('/clearrequests', 'ᴄʟᴇᴀʀ ᴀʟʟ ᴏʀ ᴏɴᴇ ᴘᴀɢᴇ'), ('/alias', 'ᴀᴅᴅ ᴏʀ ʀᴇᴍᴏᴠᴇ ᴀɴᴏᴛʜᴇʀ ɴᴀᴍᴇ ꜰᴏʀ ᴀ ᴛɪᴛʟᴇ'), ('/aliases', 'ʟɪꜱᴛ ᴛʜᴇᴍ'), ),
         ''),
        ('bot', 'system', 'admin', 'Sᴇᴛᴛɪɴɢꜱ',
         'ʙᴏᴛ ꜱᴇᴛᴛɪɴɢꜱ',
         'ꜱᴡɪᴛᴄʜ ꜰᴇᴀᴛᴜʀᴇꜱ ᴏɴ ᴏʀ ᴏꜰꜰ ᴡɪᴛʜᴏᴜᴛ ᴀ ʀᴇꜱᴛᴀʀᴛ.',
         (('/botsettings', 'ᴏᴘᴇɴ ᴛʜᴇ ᴄᴏɴᴛʀᴏʟ ᴘᴀɴᴇʟ'), ('/stats', 'ᴜꜱᴇʀꜱ, ɢʀᴏᴜᴘꜱ ᴀɴᴅ ᴅᴀᴛᴀʙᴀꜱᴇ ᴜꜱᴀɢᴇ'), ('/logs', 'ʀᴇᴄᴇɴᴛ ʟᴏɢꜱ, ᴀᴅᴅ ᴇʀʀᴏʀꜱ ᴛᴏ ꜰɪʟᴛᴇʀ'), ('/restart', 'ʀᴇꜱᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ'), ('/admin_cmds', 'ᴇᴠᴇʀʏ ᴀᴅᴍɪɴ ᴄᴏᴍᴍᴀɴᴅ'), ),
         ''),
        ('texts', 'system', 'admin', 'Mᴇꜱꜱᴀɢᴇꜱ',
         'ᴡᴇʟᴄᴏᴍᴇ ᴀɴᴅ ᴀʙᴏᴜᴛ',
         'ᴇᴅɪᴛ ᴛʜᴇ ꜱᴛᴀʀᴛ ᴀɴᴅ ᴀʙᴏᴜᴛ ᴍᴇꜱꜱᴀɢᴇꜱ.',
         (('/setwelcome', 'ɴᴇᴡ ᴡᴇʟᴄᴏᴍᴇ ᴛᴇxᴛ ᴏʀ ᴘʜᴏᴛᴏ'), ('/setabout', 'ɴᴇᴡ ᴀʙᴏᴜᴛ ᴛᴇxᴛ ᴏʀ ᴘʜᴏᴛᴏ'), ('/addbutton', 'ᴀᴅᴅ ᴀ ᴜʀʟ ʙᴜᴛᴛᴏɴ'), ('/delbuttons', 'ʀᴇᴍᴏᴠᴇ ʏᴏᴜʀ ʙᴜᴛᴛᴏɴꜱ'), ('/resetwelcome', 'ᴅᴇꜰᴀᴜʟᴛ ᴡᴇʟᴄᴏᴍᴇ'), ('/resetabout', 'ᴅᴇꜰᴀᴜʟᴛ ᴀʙᴏᴜᴛ'), ),
         ''),
        ('access', 'system', 'admin', 'Fᴏʀᴄᴇ ꜱᴜʙ',
         'ꜰᴏʀᴄᴇ ꜱᴜʙꜱᴄʀɪʙᴇ',
         'ʀᴇǫᴜɪʀᴇ ᴜꜱᴇʀꜱ ᴛᴏ ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟꜱ ʙᴇꜰᴏʀᴇ ɢᴇᴛᴛɪɴɢ ꜰɪʟᴇꜱ.',
         (('/fsub', 'ʟɪꜱᴛ, ᴀᴅᴅ ᴏʀ ʀᴇᴍᴏᴠᴇ ᴄʜᴀɴɴᴇʟꜱ'), ),
         ''),
        ('gfilters', 'system', 'admin', 'Gʟᴏʙᴀʟ ꜰɪʟᴛᴇʀꜱ',
         'ɢʟᴏʙᴀʟ ꜰɪʟᴛᴇʀꜱ',
         'ᴋᴇʏᴡᴏʀᴅ ʀᴇᴘʟɪᴇꜱ ᴛʜᴀᴛ ᴡᴏʀᴋ ɪɴ ᴇᴠᴇʀʏ ɢʀᴏᴜᴘ.',
         (('/gfilter', 'ᴀᴅᴅ ᴏɴᴇ'), ('/gfilters', 'ʟɪꜱᴛ ᴛʜᴇᴍ'), ('/gstop', 'ʀᴇᴍᴏᴠᴇ ᴏɴᴇ'), ),
         ''),
    )
    HELP_MENU_TITLE = 'ʜᴇʟᴘ ᴍᴇɴᴜ'
    HELP_MENU_TXT = 'ꜱᴇʟᴇᴄᴛ ᴀ ᴍᴏᴅᴜʟᴇ ʙᴇʟᴏᴡ ᴛᴏ ᴠɪᴇᴡ ɪᴛꜱ ᴄᴏᴍᴍᴀɴᴅꜱ ᴀɴᴅ ᴅᴇᴛᴀɪʟꜱ:'
    HELP_SUMMARY = 'ꜱᴜᴍᴍᴀʀʏ'
    HELP_COMMANDS = 'ᴄᴏᴍᴍᴀɴᴅꜱ'
    HELP_DETAILS = 'ᴅᴇᴛᴀɪʟꜱ'
    HELP_NOT_YOURS_ALRT = "ᴛʜɪꜱ ᴍᴇɴᴜ ɪꜱɴ'ᴛ ʏᴏᴜʀꜱ. ꜱᴇɴᴅ /help ᴛᴏ ᴏᴘᴇɴ ʏᴏᴜʀ ᴏᴡɴ."
    ADMIN_CMDS_TITLE = '<b>🛠 ᴀᴅᴍɪɴ ᴄᴏᴍᴍᴀɴᴅꜱ</b>'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 4 — GROUPS
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Group approval ──────────
    BOT_ADD_TXT = """<b>ᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴀᴅᴅɪɴɢ ᴍᴇ ᴛᴏ {title} ❣️

<blockquote>⏳ ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴛʜᴇ ʙᴏᴛ ᴏᴡɴᴇʀ ᴛᴏ ᴀᴘᴘʀᴏᴠᴇ ᴛʜɪꜱ ɢʀᴏᴜᴘ.</blockquote></b>"""
    GROUP_APPROVED_TXT = """<b>✅ ɢʀᴏᴜᴘ ᴀᴘᴘʀᴏᴠᴇᴅ!

<blockquote>ꜱᴇɴᴅ ᴀ ᴍᴏᴠɪᴇ ᴏʀ ꜱᴇʀɪᴇꜱ ɴᴀᴍᴇ ᴛᴏ ꜱᴇᴀʀᴄʜ 🔎</blockquote></b>"""
    CHAT_RESTRICTED_TXT = """<b>ᴄʜᴀᴛ ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ 🐞

ᴍʏ ᴀᴅᴍɪɴꜱ ʜᴀᴠᴇ ʀᴇꜱᴛʀɪᴄᴛᴇᴅ ᴍᴇ ꜰʀᴏᴍ ᴡᴏʀᴋɪɴɢ ʜᴇʀᴇ! ɪꜰ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴋɴᴏᴡ ᴍᴏʀᴇ ᴀʙᴏᴜᴛ ɪᴛ, ᴄᴏɴᴛᴀᴄᴛ ꜱᴜᴘᴘᴏʀᴛ.</b>"""
    LEAVE_CHAT_TXT = """<b>ʜᴇʟʟᴏ ꜰʀɪᴇɴᴅꜱ,
ᴍʏ ᴀᴅᴍɪɴ ʜᴀꜱ ᴛᴏʟᴅ ᴍᴇ ᴛᴏ ʟᴇᴀᴠᴇ ᴛʜɪꜱ ɢʀᴏᴜᴘ, ꜱᴏ ɪ ʜᴀᴠᴇ ᴛᴏ ɢᴏ! ɪꜰ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴀᴅᴅ ᴍᴇ ᴀɢᴀɪɴ, ᴄᴏɴᴛᴀᴄᴛ ꜱᴜᴘᴘᴏʀᴛ.</b>"""

    # ────────── Group settings table ──────────
    SETTINGS_TITLE = 'ɢʀᴏᴜᴘ ꜱᴇᴛᴛɪɴɢꜱ'
    SETTING_LABELS = {
        'auto_filter': 'ᴀᴜᴛᴏ ꜰɪʟᴛᴇʀ',
        'button_mode': 'ᴏɴᴇ ʙᴜᴛᴛᴏɴ ᴘᴇʀ ꜰɪʟᴇ',
        'link_results': 'ʟɪɴᴋᴇᴅ ꜰɪʟᴇ ɴᴀᴍᴇꜱ',
        'auto_delete': 'ᴀᴜᴛᴏ ᴅᴇʟᴇᴛᴇ',
        'digest': 'ᴛᴏᴘ 10 ᴘᴏꜱᴛꜱ',
        'latest_digest': 'ʟᴀᴛᴇꜱᴛ ᴘᴏꜱᴛꜱ',
        'release_digest': 'ʀᴇʟᴇᴀꜱᴇ ᴘᴏꜱᴛꜱ',
        'top_poster': 'ᴛᴏᴘ 10 ᴘᴏꜱᴛᴇʀ',
        'font': 'ʀᴇꜱᴜʟᴛ ꜰᴏɴᴛ',
    }
    COL_SETTING = 'ꜱᴇᴛᴛɪɴɢ'
    COL_VALUE = 'ᴠᴀʟᴜᴇ'
    COL_ACTION = 'ᴀᴄᴛɪᴏɴ'
    STATE_ON = 'ᴇɴᴀʙʟᴇᴅ'
    STATE_OFF = 'ᴅɪꜱᴀʙʟᴇᴅ'
    OFF = 'ᴏꜰꜰ'

    # ────────── Keyword filters ──────────
    FILTER_USAGE = 'ᴜꜱᴀɢᴇ : ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ /filter <code>keyword</code>, ᴏʀ /filter <code>keyword reply text</code>'
    FILTER_NO_TEXT = 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ, ᴏʀ ᴀᴅᴅ ᴛʜᴇ ʀᴇᴘʟʏ ᴛᴇxᴛ ᴀꜰᴛᴇʀ ᴛʜᴇ ᴋᴇʏᴡᴏʀᴅ.'
    FILTER_SAVED = '<b>✅ ꜰɪʟᴛᴇʀ ꜱᴀᴠᴇᴅ : <code>{keyword}</code></b>'
    FILTERS_TXT = """<b>📚 {title}</b>

{lines}"""
    FILTERS_GROUP_TITLE = 'ꜰɪʟᴛᴇʀꜱ ɪɴ ᴛʜɪꜱ ɢʀᴏᴜᴘ'
    FILTERS_GLOBAL_TITLE = 'ɢʟᴏʙᴀʟ ꜰɪʟᴛᴇʀꜱ'
    FILTER_STOP_USAGE = 'ᴜꜱᴀɢᴇ : /stop <code>keyword</code>'
    FILTER_REMOVED = '✅ ʀᴇᴍᴏᴠᴇᴅ.'
    FILTER_MISSING = 'ɴᴏ ꜱᴜᴄʜ ꜰɪʟᴛᴇʀ.'
    FILTERS_CLEARED = '✅ ʀᴇᴍᴏᴠᴇᴅ {count} ꜰɪʟᴛᴇʀ(ꜱ).'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 5 — BOT ADMIN (only you see these)
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Bot settings panel ──────────
    BOTSETTINGS_TXT = "ᴄʜᴀɴɢᴇꜱ ᴀᴘᴘʟʏ ɪᴍᴍᴇᴅɪᴀᴛᴇʟʏ. ᴀ ɢʀᴏᴜᴘ'ꜱ ᴏᴡɴ /settings ᴄʜᴏɪᴄᴇꜱ ꜱᴛɪʟʟ ᴡɪɴ ᴏᴠᴇʀ ᴛʜᴇꜱᴇ ᴅᴇꜰᴀᴜʟᴛꜱ."
    BOTSETTINGS_TITLE = 'ʙᴏᴛ ꜱᴇᴛᴛɪɴɢꜱ'
    COL_MODULE = 'ᴍᴏᴅᴜʟᴇ'
    COL_STATE = 'ꜱᴛᴀᴛᴇ'
    TOGGLE_LABELS = {
        'rich_messages': 'ᴛᴀʙʟᴇ-ꜱᴛʏʟᴇ ᴍᴇɴᴜꜱ',
        'maintenance': 'ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ',
        'fsub': 'ꜰᴏʀᴄᴇ ꜱᴜʙꜱᴄʀɪʙᴇ',
        'fsub_auto_approve': 'ᴀᴜᴛᴏ-ᴀᴘᴘʀᴏᴠᴇ ᴊᴏɪɴ',
        'verification': 'ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ',
        'premium': 'ᴘʀᴇᴍɪᴜᴍ',
        'premium_upi': 'ᴘʀᴇᴍɪᴜᴍ: ᴜᴘɪ',
        'premium_stars': 'ᴘʀᴇᴍɪᴜᴍ: ꜱᴛᴀʀꜱ',
        'referrals': 'ʀᴇꜰᴇʀʀᴀʟꜱ',
        'redeem_codes': 'ʀᴇᴅᴇᴇᴍ ᴄᴏᴅᴇꜱ',
        'expiry_reminders': 'ᴇxᴘɪʀʏ ʀᴇᴍɪɴᴅᴇʀꜱ',
        'send_all': 'ꜱᴇɴᴅ ᴀʟʟ ʙᴜᴛᴛᴏɴ',
        'filters_on': 'ᴄʜᴀᴛ ꜰɪʟᴛᴇʀꜱ',
        'imdb': 'ɪᴍᴅʙ ᴄᴏᴍᴍᴀɴᴅ',
        'imdb_plot_mode': 'ɪᴍᴅʙ ᴘʟᴏᴛ',
        'inline_search': 'ɪɴʟɪɴᴇ ꜱᴇᴀʀᴄʜ',
        'stream': 'ꜱᴛʀᴇᴀᴍ ʟɪɴᴋꜱ',
        'download': 'ᴅᴏᴡɴʟᴏᴀᴅ ʟɪɴᴋꜱ',
        'pm_search': 'ᴘᴍ ꜱᴇᴀʀᴄʜ',
        'pm_auto_delete': 'ᴘᴍ ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ',
        'record_requests': 'ʀᴇᴄᴏʀᴅ ʀᴇǫᴜᴇꜱᴛꜱ',
        'notify_requests': 'ɴᴏᴛɪꜰʏ ᴡʜᴇɴ ᴀᴅᴅᴇᴅ',
        'link_results': 'ʟɪɴᴋ ʀᴇꜱᴜʟᴛꜱ',
        'button_mode': 'ᴏɴᴇ ʙᴜᴛᴛᴏɴ/ꜰɪʟᴇ',
        'colored_buttons': 'ᴄᴏʟᴏᴜʀᴇᴅ ʙᴜᴛᴛᴏɴꜱ',
        'dedupe_old_files': 'ꜱᴋɪᴘ ɪᴅᴇɴᴛɪᴄᴀʟ ꜰɪʟᴇꜱ',
        'learn_bad_words': 'ʟᴇᴀʀɴ ʙᴀᴅ ᴡᴏʀᴅꜱ',
        'top_poster': 'ᴛᴏᴘ 10 ᴘᴏꜱᴛᴇʀ',
        'landscape_poster': 'ʟᴀɴᴅꜱᴄᴀᴘᴇ ᴘᴏꜱᴛᴇʀ',
        'protect_content': 'ᴘʀᴏᴛᴇᴄᴛ ᴄᴏɴᴛᴇɴᴛ',
        'digest_default': 'ᴅᴇꜰᴀᴜʟᴛ ᴛᴏᴘ ᴘᴏꜱᴛ',
        'latest_default': 'ᴅᴇꜰᴀᴜʟᴛ ʟᴀᴛᴇꜱᴛ ᴘᴏꜱᴛ',
        'release_default': 'ᴅᴇꜰᴀᴜʟᴛ ʀᴇʟᴇᴀꜱᴇ ᴘᴏꜱᴛ',
        'result_font': 'ʀᴇꜱᴜʟᴛ ꜰᴏɴᴛ',
    }

    # ────────── Start-up, restart and status ──────────
    RESTART_TXT = """<b>{bot} Bᴏᴛ Rᴇsᴛᴀʀᴛᴇᴅ !

📅 Dᴀᴛᴇ : <code>{date}</code>
⏰ Tɪᴍᴇ : <code>{time}</code>
🌐 Tɪᴍᴇᴢᴏɴᴇ : <code>{timezone}</code>
🛠️ Bᴜɪʟᴅ Sᴛᴀᴛᴜs: <code> ᴠ1.0.0 [ ꜱᴛᴀʙʟᴇ ]</code>
</b>"""
    RESTARTING_TXT = """<b>♻️ ʀᴇꜱᴛᴀʀᴛɪɴɢ...

ʀᴇǫᴜᴇꜱᴛᴇᴅ ʙʏ {who}.
ᴛʜᴇ ʙᴏᴛ ᴡɪʟʟ ʙᴇ ʙᴀᴄᴋ ɪɴ ᴀ ꜰᴇᴡ ꜱᴇᴄᴏɴᴅꜱ.</b>"""
    STATUS_TXT = """<b>🗃ᴜsᴇʀs ᴅᴀᴛᴀʙᴀsᴇ 🗃

» ᴛᴏᴛᴀʟ ᴜꜱᴇʀꜱ - {users}
» ᴛᴏᴛᴀʟ ɢʀᴏᴜᴘꜱ - {approved} ({pending} ᴘᴇɴᴅɪɴɢ)
» ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀꜱ - {premium}
» ʙʟᴏᴄᴋᴇᴅ - {blocked} · ʙᴀɴɴᴇᴅ - {banned}

📤 ꜰɪʟᴇꜱ ᴅᴀᴛᴀʙᴀꜱᴇ 📤
{db_blocks}

📈 ʟɪʙʀᴀʀʏ 📈

» ᴛᴏᴛᴀʟ ꜰɪʟᴇꜱ - {total_files}
» ᴄʜᴀɴɴᴇʟꜱ - {channels}
» ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ ʀᴇᴍᴏᴠᴇᴅ - {dupes}
» ʀᴇǫᴜᴇꜱᴛꜱ ᴏᴘᴇɴ - {open} · ᴅᴏɴᴇ - {notified}

🤖 ʙᴏᴛ ᴅᴇᴛᴀɪʟꜱ 🤖

» ᴜᴘᴛɪᴍᴇ - {uptime}
» ǫᴜᴇᴜᴇᴅ ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇꜱ - {queued}</b>"""
    STATUS_DB_TXT = """
» ᴅᴀᴛᴀʙᴀꜱᴇ {n} - {files} ꜰɪʟᴇꜱ
» ᴅʙ ꜱᴛᴏʀᴀɢᴇ - {used} / {cap} MB
» ꜰʀᴇᴇ ꜱᴛᴏʀᴀɢᴇ - {free} MB"""

    # ────────── Users, groups and bans ──────────
    BAN_USAGE = 'ᴜꜱᴀɢᴇ : /ban <code>user_id</code> [ʀᴇᴀꜱᴏɴ]'
    BAN_ADMIN = "ɪ ᴡᴏɴ'ᴛ ʙᴀɴ ᴀɴ ᴀᴅᴍɪɴ."
    BANNED_DONE = '🚫 ʙᴀɴɴᴇᴅ <code>{user_id}</code>.'
    BANNED_USERS_TXT = """<b>🚫 ʙᴀɴɴᴇᴅ ᴜꜱᴇʀꜱ</b>

{lines}"""
    UNBAN_USAGE = 'ᴜꜱᴀɢᴇ : /unban <code>user_id</code>'
    UNBAN_DONE = '✅ ᴜɴʙᴀɴɴᴇᴅ.'
    UNBAN_UNKNOWN = "ᴛʜᴀᴛ ᴜꜱᴇʀ ɪꜱɴ'ᴛ ɪɴ ᴛʜᴇ ᴅᴀᴛᴀʙᴀꜱᴇ."
    USERS_TXT = """<b>🗃 ᴜꜱᴇʀꜱ ᴅᴀᴛᴀʙᴀꜱᴇ 🗃

» ᴛᴏᴛᴀʟ ᴜꜱᴇʀꜱ - {total}
» ᴄᴀɴ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ - {started}
» ʙʟᴏᴄᴋᴇᴅ - {blocked}
» ʙᴀɴɴᴇᴅ - {banned}
» ᴘʀᴇᴍɪᴜᴍ - {premium}

/users <code>export</code> ꜰᴏʀ ᴛʜᴇ ꜰᴜʟʟ ʟɪꜱᴛ</b>"""
    USERS_CAPTION = '{count} ᴜꜱᴇʀꜱ'
    CHATS_TXT = """<b>💬 ɢʀᴏᴜᴘꜱ</b>

{lines}"""
    CHATS_CAPTION = '{count} ᴄʜᴀᴛꜱ'
    CHAT_STATUS_USAGE = 'ᴜꜱᴀɢᴇ : /{cmd} <code>chat_id</code>'
    UNKNOWN_GROUP = "ɪ ᴅᴏɴ'ᴛ ᴋɴᴏᴡ ᴛʜᴀᴛ ɢʀᴏᴜᴘ. ᴀᴅᴅ ᴍᴇ ᴛᴏ ɪᴛ ꜰɪʀꜱᴛ."
    APPROVED_DONE = '✅ ᴀᴘᴘʀᴏᴠᴇᴅ.'
    DISABLED_DONE = '⛔ ᴅɪꜱᴀʙʟᴇᴅ.'
    LOG_TEXT_P = """#NewUser

Iᴅ = <code>{user_id}</code>
Nᴀᴍᴇ - {mention}"""
    LOG_TEXT_G = """#NewGroup

Gʀᴏᴜᴘ = {title}
Iᴅ = <code>{chat_id}</code>
Tᴏᴛᴀʟ Mᴇᴍʙᴇʀs = <code>{members}</code>
Aᴅᴅᴇᴅ Bʏ - {added_by}"""
    UNKNOWN = 'ᴜɴᴋɴᴏᴡɴ'
    LOGS_EMPTY = 'ɴᴏ ʟᴏɢ ʟɪɴᴇꜱ ʏᴇᴛ.'
    LOGS_CAPTION = 'ʟᴀꜱᴛ {count} ʟɪɴᴇꜱ'
    LOGS_ERRORS_CAPTION = 'ʟᴀꜱᴛ {count} ᴡᴀʀɴɪɴɢ/ᴇʀʀᴏʀ ʟɪɴᴇꜱ'

    # ────────── Indexing ──────────
    INDEX_PANEL_TXT = """╔════❰ ɪɴᴅᴇxɪɴɢ ꜱᴛᴀᴛᴜꜱ ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼<b>🕵 ꜰᴇᴛᴄʜᴇᴅ Mꜱɢ :</b> <code>{seen} / {total}</code>
║┃
║┣⪼<b>✅ ꜱᴀᴠᴇᴅ ꜰɪʟᴇꜱ :</b> <code>{saved}</code>
║┃
║┣⪼<b>👥 ᴅᴜᴘʟɪᴄᴀᴛᴇ Mꜱɢ :</b> <code>{duplicate}</code>
║┃
║┣⪼<b>🚫 ᴅᴇʟᴇᴛᴇᴅ Mꜱɢ :</b> <code>{deleted}</code>
║┃
║┣⪼<b>🪆 ɴᴏɴ-ᴍᴇᴅɪᴀ ꜱᴋɪᴘᴘᴇᴅ :</b> <code>{skipped}</code>
║┃
║┣⪼<b>⚠️ ꜰᴀɪʟᴇᴅ :</b> <code>{failed}</code>
║┃
║┣⪼<b>⚡ ꜱᴘᴇᴇᴅ :</b> <code>{speed} msg/s</code>
║┃
║┣⪼<b>⏱ ᴇʟᴀᴘꜱᴇᴅ :</b> <code>{elapsed}</code> · <b>ᴇᴛᴀ :</b> <code>{eta}</code>
║┃
║┣⪼<b>📊 ᴄᴜʀʀᴇɴᴛ ꜱᴛᴀᴛᴜꜱ :</b> <code>{status}</code>
║┃
║┣⪼<b>𖨠 ᴘᴇʀᴄᴇɴᴛᴀɢᴇ :</b> <code>{percent}</code> %
║╰━━━━━━━━━━━━━━━➣
╚════❰ {bar} ❱══❍⊱❁۪۪"""
    INDEX_TITLE_TXT = """<b>📣 {title}</b>
"""
    INDEX_STARTING_TXT = '<b>⏳ ꜱᴛᴀʀᴛɪɴɢ...</b>'
    INDEX_BUSY_TXT = '<b>⚠️ ᴀɴ ɪɴᴅᴇxɪɴɢ ᴊᴏʙ ɪꜱ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ. ᴜꜱᴇ /index_cancel ᴛᴏ ꜱᴛᴏᴘ ɪᴛ.</b>'
    INDEX_NO_ACCESS_TXT = """<b>❌ ɪ ᴄᴀɴ'ᴛ ᴀᴄᴄᴇꜱꜱ ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ : <code>{error}</code>
ᴍᴀᴋᴇ ᴍᴇ ᴀɴ ᴀᴅᴍɪɴ ᴛʜᴇʀᴇ ꜰɪʀꜱᴛ.</b>"""
    INDEX_USAGE_TXT = """<b>📥 ɪɴᴅᴇx ᴀ ᴄʜᴀɴɴᴇʟ

ᴇᴀꜱɪᴇꜱᴛ : ꜰᴏʀᴡᴀʀᴅ ᴛʜᴇ ɴᴇᴡᴇꜱᴛ ꜰɪʟᴇ ꜰʀᴏᴍ ʏᴏᴜʀ ᴅᴀᴛᴀʙᴀꜱᴇ ᴄʜᴀɴɴᴇʟ ᴛᴏ ᴍᴇ.

ᴏʀ ᴜꜱᴇ ᴀ ᴄᴏᴍᴍᴀɴᴅ :</b>
/index <code>channel_id last_message_id</code>
/index <code>channel_id first_id last_id</code>
/index <code>https://t.me/c/…/last_message</code>"""
    INDEX_CONFIRM_TXT = """<b><u>ᴅᴏᴜʙʟᴇ ᴄʜᴇᴄᴋɪɴɢ ⚠️</u></b>

<b>★ ᴄʜᴀɴɴᴇʟ :</b> <code>{title}</code>
<b>★ ʟᴀꜱᴛ ᴍᴇꜱꜱᴀɢᴇ ɪᴅ :</b> <code>{last}</code>

<i>° ᴀʟʀᴇᴀᴅʏ ɪɴᴅᴇxᴇᴅ ꜰɪʟᴇꜱ ᴀʀᴇ ꜱᴋɪᴘᴘᴇᴅ, ꜱᴏ ɪᴛ ɪꜱ ꜱᴀꜰᴇ ᴛᴏ ʀᴜɴ ᴀɢᴀɪɴ.</i>

<b>ɴᴇᴇᴅ ꜱᴇᴛꜱᴋɪᴘ 👉🏻 /setskip</b> (ᴄᴜʀʀᴇɴᴛ : <code>{skip}</code>)"""
    SKIP_SET_TXT = '<b>✅ ꜱᴋɪᴘ ɴᴜᴍʙᴇʀ ꜱᴇᴛ ᴀꜱ <code>{skip}</code></b>'
    SKIP_USAGE_TXT = '<b>ɢɪᴠᴇ ᴍᴇ ᴀ ꜱᴋɪᴘ ɴᴜᴍʙᴇʀ: <code>/setskip 100</code> (<code>0</code> ᴛᴏ ʀᴇꜱᴇᴛ)</b>'
    SKIP_ALL_TXT = '<b>ɴᴏᴛʜɪɴɢ ᴛᴏ ɪɴᴅᴇx: ᴛʜᴇ ꜱᴋɪᴘ ɴᴜᴍʙᴇʀ ɪꜱ <code>{skip}</code>. ᴜꜱᴇ /setskip 0.</b>'
    INDEX_CANCELLING_TXT = '<b>⏹ ᴄᴀɴᴄᴇʟʟɪɴɢ ᴀꜰᴛᴇʀ ᴛʜᴇ ᴄᴜʀʀᴇɴᴛ ʙᴀᴛᴄʜ…</b>'
    INDEX_FINISHED_LOG = """<b>📥 ɪɴᴅᴇxɪɴɢ ꜰɪɴɪꜱʜᴇᴅ ({title})

» ꜱᴀᴠᴇᴅ - {saved}
» ᴀʟʀᴇᴀᴅʏ ɪɴᴅᴇxᴇᴅ - {duplicate}</b>"""
    STATUS_RUNNING = 'ɪɴᴅᴇxɪɴɢ'
    STATUS_DONE = 'ᴄᴏᴍᴘʟᴇᴛᴇᴅ ✅'
    STATUS_STOPPED = 'ᴄᴀɴᴄᴇʟʟᴇᴅ ⏹'
    CONNECT_USAGE = 'ᴜꜱᴀɢᴇ : /connect <code>channel_id</code>'
    CONNECT_FAILED = "❌ ɪ ᴄᴀɴ'ᴛ ᴀᴄᴄᴇꜱꜱ ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ : {error}"
    CONNECTED_TXT = '<b>✅ ᴄᴏɴɴᴇᴄᴛᴇᴅ {title}. ɴᴇᴡ ꜰɪʟᴇꜱ ᴀʀᴇ ɪɴᴅᴇxᴇᴅ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ.</b>'
    DISCONNECT_USAGE = 'ᴜꜱᴀɢᴇ : /disconnect <code>channel_id</code>'
    DISCONNECTED_TXT = '✅ ᴅɪꜱᴄᴏɴɴᴇᴄᴛᴇᴅ.'
    NOT_CONNECTED_TXT = "ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ ᴡᴀꜱɴ'ᴛ ᴄᴏɴɴᴇᴄᴛᴇᴅ."
    ENV_CHANNEL_NOTE = """
(ɪᴛ ɪꜱ ꜱᴛɪʟʟ ʟɪꜱᴛᴇᴅ ɪɴ ᴛʜᴇ CHANNELS ᴇɴᴠ ᴠᴀʀ.)"""
    CHANNELS_TXT = """<b>📡 ᴄᴏɴɴᴇᴄᴛᴇᴅ ᴄʜᴀɴɴᴇʟꜱ</b>

{lines}"""

    # ────────── Broadcast ──────────
    BROADCAST_BUSY_ALRT = 'ᴀ ʙʀᴏᴀᴅᴄᴀꜱᴛ ɪꜱ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ.'
    BROADCAST_USAGE = """ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ
/broadcast <code>[users|premium|groups|all] [pin]</code>
(ᴅᴇꜰᴀᴜʟᴛ : ᴜꜱᴇʀꜱ · <code>pin</code> ᴘɪɴꜱ ɪᴛ ɪɴ ɢʀᴏᴜᴘꜱ)"""
    BROADCAST_BUSY = '<b>⚠️ ᴀ ʙʀᴏᴀᴅᴄᴀꜱᴛ ɪꜱ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ. ᴜꜱᴇ /broadcast_cancel ᴛᴏ ꜱᴛᴏᴘ ɪᴛ.</b>'
    BROADCAST_EMPTY = '<b>ᴛʜᴇʀᴇ ɪꜱ ɴᴏʙᴏᴅʏ ᴛᴏ ꜱᴇɴᴅ ᴛʜɪꜱ ᴛᴏ.</b>'
    BROADCAST_CONFIRM = """<b><u>ᴅᴏᴜʙʟᴇ ᴄʜᴇᴄᴋɪɴɢ ⚠️</u></b>

<b>★ ᴀᴜᴅɪᴇɴᴄᴇ :</b> <code>{audience}</code>
<b>★ ʀᴇᴄɪᴘɪᴇɴᴛꜱ :</b> <code>{total}</code>
<b>★ ᴇꜱᴛɪᴍᴀᴛᴇᴅ ᴛɪᴍᴇ :</b> <code>{eta}</code>

<b>ɪꜰ ᴇᴠᴇʀʏᴛʜɪɴɢ ᴀʙᴏᴠᴇ ɪꜱ ᴄᴏʀʀᴇᴄᴛ, ᴛᴀᴘ ꜱᴇɴᴅ.</b>"""
    BROADCAST_PANEL_TXT = """╔════❰ ʙʀᴏᴀᴅᴄᴀꜱᴛ ꜱᴛᴀᴛᴜꜱ ❱═❍⊱❁۪۪
║╭━━━━━━━━━━━━━━━➣
║┣⪼<b>👥 ᴛᴏᴛᴀʟ :</b> <code>{total}</code>
║┃
║┣⪼<b>✅ ꜱᴜᴄᴄᴇꜱꜱ :</b> <code>{sent}</code>
║┃
║┣⪼<b>⛔ ʙʟᴏᴄᴋᴇᴅ :</b> <code>{blocked}</code>
║┃
║┣⪼<b>🗑 ɢʀᴏᴜᴘꜱ ʟᴇꜰᴛ :</b> <code>{left}</code>
║┃
║┣⪼<b>⚠️ ꜰᴀɪʟᴇᴅ :</b> <code>{failed}</code>
║┃
║┣⪼<b>⏱ ᴛɪᴍᴇ :</b> <code>{elapsed}</code>
║┃
║┣⪼<b>📊 ᴄᴜʀʀᴇɴᴛ ꜱᴛᴀᴛᴜꜱ :</b> <code>{status}</code>
║┃
║┣⪼<b>𖨠 ᴘᴇʀᴄᴇɴᴛᴀɢᴇ :</b> <code>{percent}</code> %
║╰━━━━━━━━━━━━━━━➣
╚════❰ {audience} ❱══❍⊱❁۪۪"""
    BROADCAST_STARTING = '<b>📤 ʙʀᴏᴀᴅᴄᴀꜱᴛɪɴɢ ʏᴏᴜʀ ᴍᴇꜱꜱᴀɢᴇ...</b>'
    BROADCAST_CANCELLED = '<b>❌ ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴄᴀɴᴄᴇʟʟᴇᴅ.</b>'
    BROADCAST_STOPPING = '<b>⏹ ꜱᴛᴏᴘᴘɪɴɢ ᴀꜰᴛᴇʀ ᴛʜᴇ ᴄᴜʀʀᴇɴᴛ ʙᴀᴛᴄʜ…</b>'
    STATUS_SENDING = 'ꜱᴇɴᴅɪɴɢ'

    # ────────── Delete, cleanup and junk words ──────────
    DELETE_USAGE = 'ᴜꜱᴀɢᴇ : /delete <code>keywords</code>, ᴏʀ ʀᴇᴘʟʏ ᴛᴏ ᴀ ꜰɪʟᴇ ᴡɪᴛʜ /delete.'
    DELETE_REPLY_FILE = 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ꜰɪʟᴇ ꜱᴇɴᴛ ʙʏ ᴛʜᴇ ʙᴏᴛ.'
    DELETE_NO_MATCH = 'ɴᴏᴛʜɪɴɢ ɪɴ ᴛʜᴇ ɪɴᴅᴇx ᴍᴀᴛᴄʜᴇꜱ ᴛʜᴀᴛ.'
    DELETE_CONFIRM = """<b><u>ᴅᴏᴜʙʟᴇ ᴄʜᴇᴄᴋɪɴɢ ⚠️</u></b>

<b>★ ꜰɪʟᴇꜱ :</b> <code>{total}</code>
<b>★ ᴛᴀʀɢᴇᴛ :</b> {label}

<b>ᴇxᴀᴍᴘʟᴇꜱ :</b>
{examples}

<i>° ᴏɴʟʏ ᴛʜᴇ ɪɴᴅᴇx ɪꜱ ᴄʜᴀɴɢᴇᴅ; ᴘᴏꜱᴛꜱ ɪɴ ʏᴏᴜʀ ᴄʜᴀɴɴᴇʟꜱ ꜱᴛᴀʏ ᴜɴᴛᴏᴜᴄʜᴇᴅ.</i>"""
    DELETE_CANCELLED = '<b>ᴄᴀɴᴄᴇʟʟᴇᴅ. ɴᴏᴛʜɪɴɢ ᴡᴀꜱ ᴅᴇʟᴇᴛᴇᴅ.</b>'
    DELETED_TXT = '<b>✅ ʀᴇᴍᴏᴠᴇᴅ {removed} ꜰɪʟᴇ(ꜱ) ꜰʀᴏᴍ ᴛʜᴇ ɪɴᴅᴇx.</b>'
    PURGE_USAGE = 'ᴜꜱᴀɢᴇ : /purge <code>channel_id</code> (ʀᴇᴍᴏᴠᴇꜱ ᴇᴠᴇʀʏᴛʜɪɴɢ ɪɴᴅᴇxᴇᴅ ꜰʀᴏᴍ ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ)'
    LABEL_EXACT_FILE = 'ᴛʜᴀᴛ ᴇxᴀᴄᴛ ꜰɪʟᴇ'
    LABEL_KEYWORDS = 'ᴋᴇʏᴡᴏʀᴅꜱ <code>{words}</code>'
    LABEL_CHANNEL = 'ᴇᴠᴇʀʏᴛʜɪɴɢ ɪɴᴅᴇxᴇᴅ ꜰʀᴏᴍ <code>{channel}</code>'
    DELETING_TXT = '<b>🗑 ᴅᴇʟᴇᴛɪɴɢ {total} ꜰɪʟᴇ(ꜱ)…</b>'
    CLEANUP_PREVIEW = """<b>🧹 ᴄʟᴇᴀɴᴜᴘ ᴘʀᴇᴠɪᴇᴡ</b> (ɪɴᴅᴇx ᴏɴʟʏ, ᴄʜᴀɴɴᴇʟ ᴘᴏꜱᴛꜱ ꜱᴛᴀʏ)

» ᴇxᴀᴄᴛ ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ (ꜱᴀᴍᴇ ɴᴀᴍᴇ ᴀɴᴅ ꜱɪᴢᴇ) - <b>{groups}</b>{dupe_note}"""
    CLEANUP_DUPE_OFF = ' (DEDUPE_OLD_FILES ɪꜱ ᴏꜰꜰ, ꜱᴏ ꜱᴋɪᴘᴘᴇᴅ)'
    CLEANUP_BUSY = '<b>⚠️ ᴀ ᴄʟᴇᴀɴᴜᴘ ɪꜱ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ.</b>'
    CLEANUP_START = '<b>🧹 ᴄʟᴇᴀɴɪɴɢ ᴛʜᴇ ɪɴᴅᴇx…</b>'
    CLEANUP_DONE = '<b>✅ ᴄʟᴇᴀɴᴜᴘ ꜰɪɴɪꜱʜᴇᴅ : ʀᴇᴍᴏᴠᴇᴅ {dupes} ᴅᴜᴘʟɪᴄᴀᴛᴇ ꜰɪʟᴇ(ꜱ).</b>'
    CLEANUP_FAILED = '<b>❌ ᴄʟᴇᴀɴᴜᴘ ꜰᴀɪʟᴇᴅ : <code>{error}</code></b>'
    CLEANUP_USAGE = 'ᴜꜱᴀɢᴇ : /cleanup <code>preview</code> ᴏʀ /cleanup <code>run</code>'
    BADWORD_SUGGEST = """<b>🧹 ᴘᴏꜱꜱɪʙʟᴇ ᴊᴜɴᴋ ᴡᴏʀᴅ : <code>{word}</code>

ꜱᴇᴇɴ ɪɴ {count} ꜰɪʟᴇ ɴᴀᴍᴇꜱ ᴀᴄʀᴏꜱꜱ {titles}+ ᴛɪᴛʟᴇꜱ, ᴀʟᴡᴀʏꜱ ᴀꜰᴛᴇʀ ᴛʜᴇ ᴛɪᴛʟᴇ.
ʀᴇᴍᴏᴠᴇ ɪᴛ ꜰʀᴏᴍ ꜰɪʟᴇ ɴᴀᴍᴇꜱ ᴀɴᴅ ᴄᴀᴘᴛɪᴏɴꜱ?</b>"""
    BADWORD_APPROVED = '✅ ᴀᴘᴘʀᴏᴠᴇᴅ ʙʏ {who} : ʀᴇᴍᴏᴠɪɴɢ “{word}” ꜰʀᴏᴍ ɴᴏᴡ ᴏɴ'
    BADWORD_REJECTED = '⛔ ᴋᴇᴘᴛ ʙʏ {who} : “{word}” ᴡɪʟʟ ɴᴏᴛ ʙᴇ ꜱᴜɢɢᴇꜱᴛᴇᴅ ᴀɢᴀɪɴ'
    BADWORD_CLEANED = '<b>🧹 ᴄʟᴇᴀɴᴇᴅ {count} ᴇxɪꜱᴛɪɴɢ ꜰɪʟᴇ(ꜱ) ᴄᴏɴᴛᴀɪɴɪɴɢ “{word}”.</b>'
    BADWORD_UNUSABLE = "ᴛʜᴀᴛ ɪꜱɴ'ᴛ ᴀ ᴜꜱᴀʙʟᴇ ᴡᴏʀᴅ."
    BADWORD_ADDED = '✅ ᴀᴅᴅᴇᴅ <code>{word}</code>. ᴄʟᴇᴀɴɪɴɢ ᴇxɪꜱᴛɪɴɢ ꜰɪʟᴇꜱ…'
    BADWORD_REMOVED = '✅ ʀᴇᴍᴏᴠᴇᴅ. ʀᴜɴ /reclean ᴛᴏ ʀᴇꜱᴛᴏʀᴇ ɴᴀᴍᴇꜱ ᴏꜰ ᴀʟʀᴇᴀᴅʏ-ᴄʟᴇᴀɴᴇᴅ ꜰɪʟᴇꜱ.'
    BADWORD_NOT_LISTED = "ᴛʜᴀᴛ ᴡᴏʀᴅ ɪꜱɴ'ᴛ ɪɴ ᴛʜᴇ ᴀᴘᴘʀᴏᴠᴇᴅ ʟɪꜱᴛ (ʙᴜɪʟᴛ-ɪɴ ᴡᴏʀᴅꜱ ᴄᴀɴ'ᴛ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ)."
    BADWORD_TEST = """<b>ʙᴇꜰᴏʀᴇ :</b> <code>{before}</code>
<b>ᴀꜰᴛᴇʀ :</b> <code>{after}</code>
<b>ʀᴇᴍᴏᴠᴇᴅ :</b> {removed}"""
    BADWORD_USAGE = """<b>ᴊᴜɴᴋ ᴡᴏʀᴅ ᴄᴏᴍᴍᴀɴᴅꜱ</b>

/badword ᴀᴅᴅ <code>word</code>
ʀᴇᴍᴏᴠᴇ ᴛʜɪꜱ ᴡᴏʀᴅ ꜰʀᴏᴍ ꜰɪʟᴇ ɴᴀᴍᴇꜱ.

/badword ʀᴇᴍᴏᴠᴇ <code>word</code>
ꜱᴛᴏᴘ ʀᴇᴍᴏᴠɪɴɢ ᴛʜɪꜱ ᴡᴏʀᴅ.

/badword ᴛᴇꜱᴛ <code>file name</code>
ᴘʀᴇᴠɪᴇᴡ ᴛʜᴇ ᴄʟᴇᴀɴᴇᴅ ɴᴀᴍᴇ.

/badword ᴀᴘᴘʀᴏᴠᴇᴀʟʟ
ᴀᴘᴘʀᴏᴠᴇ ᴇᴠᴇʀʏ ᴘᴇɴᴅɪɴɢ ᴡᴏʀᴅ ᴀɴᴅ ʀᴇᴍᴏᴠᴇ ᴛʜᴇᴍ ꜰʀᴏᴍ ꜰɪʟᴇ ɴᴀᴍᴇꜱ.

/badword ᴄʟᴇᴀʀᴘᴇɴᴅɪɴɢ
ᴇᴍᴘᴛʏ ᴛʜᴇ ᴘᴇɴᴅɪɴɢ ʟɪꜱᴛ ᴡɪᴛʜᴏᴜᴛ ᴄʜᴀɴɢɪɴɢ ᴀɴʏ ꜰɪʟᴇ.

/badwords
ꜱʜᴏᴡ ᴀᴘᴘʀᴏᴠᴇᴅ ᴀɴᴅ ᴘᴇɴᴅɪɴɢ ᴡᴏʀᴅꜱ.

/reclean
ᴄʟᴇᴀɴ ᴀʟʟ ꜱᴛᴏʀᴇᴅ ꜰɪʟᴇ ɴᴀᴍᴇꜱ ᴀɢᴀɪɴ."""
    BADWORD_NONE_PENDING = 'ɴᴏ ᴡᴏʀᴅꜱ ᴀʀᴇ ᴘᴇɴᴅɪɴɢ.'
    BADWORD_APPROVE_ASK = '<b>{count} ᴘᴇɴᴅɪɴɢ ᴡᴏʀᴅꜱ:</b> {words}\n\nᴛʜᴇʏ ᴡɪʟʟ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ꜰʀᴏᴍ ꜰɪʟᴇ ɴᴀᴍᴇꜱ. ꜱᴇɴᴅ <code>/badword approveall confirm</code>'
    BADWORD_APPROVED_ALL = '<b>✅ ᴀᴘᴘʀᴏᴠᴇᴅ {count} ᴡᴏʀᴅꜱ. ᴄʟᴇᴀɴɪɴɢ ꜰɪʟᴇ ɴᴀᴍᴇꜱ…</b>'
    BADWORD_APPROVED_ALL_DONE = '<b>🧹 ᴄʟᴇᴀɴᴇᴅ {count} ꜰɪʟᴇꜱ.</b>'
    BADWORD_CLEARED = '<b>✅ ᴄʟᴇᴀʀᴇᴅ {count} ᴘᴇɴᴅɪɴɢ ᴡᴏʀᴅꜱ.</b>'
    CLEARREQ_USAGE = """<b>ᴄʟᴇᴀʀ ᴘᴇɴᴅɪɴɢ ʀᴇǫᴜᴇꜱᴛꜱ</b>

/clearrequests ᴀʟʟ
ᴄʟᴇᴀʀ ᴇᴠᴇʀʏ ᴘᴇɴᴅɪɴɢ ʀᴇǫᴜᴇꜱᴛ.

/clearrequests <code>2</code>
ᴄʟᴇᴀʀ ᴏɴʟʏ ᴘᴀɢᴇ 2 ᴏꜰ /requests."""
    CLEARREQ_ASK = '<b>ᴛʜɪꜱ ᴡɪʟʟ ᴄʟᴇᴀʀ {count} ᴛɪᴛʟᴇꜱ ({what}). ᴜꜱᴇʀꜱ ᴡᴏɴ\'ᴛ ʙᴇ ɴᴏᴛɪꜰɪᴇᴅ.</b>\n\nꜱᴇɴᴅ <code>/clearrequests {arg} confirm</code>'
    CLEARREQ_DONE = '<b>✅ ᴄʟᴇᴀʀᴇᴅ {count} ᴛɪᴛʟᴇꜱ ({what}).</b>'
    CLEARREQ_EMPTY = 'ɴᴏᴛʜɪɴɢ ᴛᴏ ᴄʟᴇᴀʀ.'
    BADWORDS_TXT = """<b>✅ ᴀᴘᴘʀᴏᴠᴇᴅ</b> ({count}) : {approved}

<b>⏳ ᴀᴡᴀɪᴛɪɴɢ ʏᴏᴜʀ ᴅᴇᴄɪꜱɪᴏɴ</b> : {pending}"""
    RECLEAN_BUSY = '<b>⚠️ ᴀ ᴄʟᴇᴀɴ-ᴜᴘ ɪꜱ ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ.</b>'
    RECLEAN_START = '<b>🧹 ʀᴇ-ᴄʟᴇᴀɴɪɴɢ ᴀʟʟ ɪɴᴅᴇxᴇᴅ ꜰɪʟᴇꜱ…</b>'
    RECLEAN_PROGRESS = '<b>🧹 ᴄʜᴇᴄᴋᴇᴅ {checked} · ᴄʜᴀɴɢᴇᴅ {changed}</b>'
    RECLEAN_DONE = '<b>✅ ᴅᴏɴᴇ : ᴄʜᴇᴄᴋᴇᴅ {checked} ꜰɪʟᴇꜱ, ᴄʜᴀɴɢᴇᴅ {changed}.</b>'
    NOTHING = 'ɴᴏᴛʜɪɴɢ'

    # ────────── Requests and aliases ──────────
    REQUEST_LOG_TXT = """<b>#𝐑𝐄𝐐𝐔𝐄𝐒𝐓

👤 ɴᴀᴍᴇ : {mention}
🆔 ɪᴅ : <code>{user_id}</code>
💬 ᴍᴇꜱꜱᴀɢᴇ : <code>{query}</code>
📍 ꜰʀᴏᴍ : {where}</b>"""
    REQUEST_REPORT_TXT = """<b>🔔 <code>{title}</code> ɪꜱ ɴᴏᴡ ᴀᴠᴀɪʟᴀʙʟᴇ

» ᴛᴏᴛᴀʟ ʀᴇǫᴜᴇꜱᴛꜱ - {total}
» ᴅᴍ ꜱᴇɴᴛ - {dm}
» ᴍᴇɴᴛɪᴏɴᴇᴅ ɪɴ ɢʀᴏᴜᴘ - {mention}
» ʙʟᴏᴄᴋᴇᴅ ᴛʜᴇ ʙᴏᴛ - {blocked}
» ᴄᴏᴜʟᴅ ɴᴏᴛ ʀᴇᴀᴄʜ - {unreachable}</b>"""
    OPEN_REQUESTS_TXT = """<b>📋 ᴏᴘᴇɴ ʀᴇǫᴜᴇꜱᴛꜱ</b>

⏳ ᴡᴀɪᴛɪɴɢ : <b>{open}</b>    ✅ ᴄᴏᴍᴘʟᴇᴛᴇᴅ : <b>{notified}</b>

✯ ━━━━━ ✧ ━━ ✧ ━━━━━✯

{lines}"""
    OPEN_REQUESTS_LINE = '{n} <code>{query}</code>\n      🔁 <b>{requests}</b> ᴛɪᴍᴇꜱ  👥 <b>{users}</b> ᴜꜱᴇʀꜱ  🕒 {ago}'
    ALIAS_EMPTY = 'ᴛʜᴏꜱᴇ ɴᴀᴍᴇꜱ ᴄᴏɴᴛᴀɪɴ ɴᴏ ꜱᴇᴀʀᴄʜᴀʙʟᴇ ᴡᴏʀᴅꜱ.'
    ALIAS_ADDED = '✅ <code>{alias}</code> → <b>{title}</b>'
    ALIAS_RECHECKED = """
🔔 {count} ᴡᴀɪᴛɪɴɢ ʀᴇǫᴜᴇꜱᴛ(ꜱ) ʀᴇ-ᴄʜᴇᴄᴋᴇᴅ."""
    ALIAS_REMOVED = '✅ ʀᴇᴍᴏᴠᴇᴅ.'
    ALIAS_MISSING = 'ɴᴏ ꜱᴜᴄʜ ᴀʟɪᴀꜱ.'
    SEND_USAGE = '<b>ᴜꜱᴇ ᴛʜɪꜱ ᴄᴏᴍᴍᴀɴᴅ ᴀꜱ ᴀ ʀᴇᴘʟʏ ᴛᴏ ᴀɴʏ ᴍᴇꜱꜱᴀɢᴇ ᴜꜱɪɴɢ ᴛʜᴇ ᴛᴀʀɢᴇᴛ ᴄʜᴀᴛ ɪᴅ. ꜰᴏʀ ᴇɢ:  /send ᴜꜱᴇʀɪᴅ</b>'
    SEND_NOT_STARTED = "<b>ᴛʜɪꜱ ᴜꜱᴇʀ ʜᴀꜱɴ'ᴛ ꜱᴛᴀʀᴛᴇᴅ ᴛʜɪꜱ ʙᴏᴛ ʏᴇᴛ !</b>"
    SEND_DONE = '<b>ʏᴏᴜʀ ᴍᴇꜱꜱᴀɢᴇ ʜᴀꜱ ʙᴇᴇɴ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ꜱᴇɴᴛ ᴛᴏ {user}.</b>'
    SEND_ERROR = '<b>❌ ɴᴏᴛ ꜱᴇɴᴛ : <code>{error}</code></b>'
    ALIAS_USAGE = """<b>ᴜꜱᴀɢᴇ :</b>
/alias ᴀᴅᴅ <code>alternate name = Real Title</code>
/alias ʀᴇᴍᴏᴠᴇ <code>alternate name</code>
/aliases"""
    ALIASES_TXT = """<b>📚 ᴀʟɪᴀꜱᴇꜱ</b>

{lines}"""
    NONE = 'ɴᴏɴᴇ'
    NONE_YET = 'ɴᴏɴᴇ ʏᴇᴛ'

    # ────────── Update routes ──────────
    ROUTE_USAGE = """<b>ᴜꜱᴀɢᴇ :</b>
/route ᴀᴅᴅ <code>index_channel update_channel</code>
/route ʀᴇᴍᴏᴠᴇ <code>index_channel [update_channel]</code>
/routes"""
    ROUTE_NEED_ADMIN = '❌ ᴍᴀᴋᴇ ᴛʜᴇ ʙᴏᴛ ᴀɴ ᴀᴅᴍɪɴ ᴏꜰ ᴛʜᴀᴛ ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ ꜰɪʀꜱᴛ (ɪᴛ ᴍᴜꜱᴛ ʙᴇ ᴀʙʟᴇ ᴛᴏ ᴘᴏꜱᴛ).'
    ROUTE_ADDED = '✅ ʀᴏᴜᴛᴇ ᴀᴅᴅᴇᴅ.'
    ROUTE_REMOVED = '✅ ʀᴇᴍᴏᴠᴇᴅ.'
    ROUTE_MISSING = "ᴛʜᴀᴛ ʀᴏᴜᴛᴇ ᴡᴀꜱɴ'ᴛ ᴀᴅᴅᴇᴅ ᴡɪᴛʜ /route."
    ROUTE_ENV_NOTE = """
(ʀᴏᴜᴛᴇꜱ ꜰʀᴏᴍ ᴛʜᴇ UPDATE_ROUTES ᴇɴᴠ ᴠᴀʀ ᴍᴜꜱᴛ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ᴛʜᴇʀᴇ.)"""
    ROUTES_TXT = """<b>🔀 ᴜᴘᴅᴀᴛᴇ ʀᴏᴜᴛᴇꜱ</b>

{lines}"""

    # ────────── Force subscribe setup ──────────
    FSUB_LIST_TXT = """<b>📢 ꜰᴏʀᴄᴇ-ꜱᴜʙꜱᴄʀɪʙᴇ ᴄʜᴀɴɴᴇʟꜱ</b>

{lines}

/fsub ᴀᴅᴅ <code>channel_id</code> [ᴘᴜʙʟɪᴄ]
/fsub ʀᴇᴍᴏᴠᴇ <code>channel_id</code>"""
    FSUB_USAGE = 'ᴜꜱᴀɢᴇ : /fsub ᴀᴅᴅ|ʀᴇᴍᴏᴠᴇ <code>channel_id</code> [ᴘᴜʙʟɪᴄ]'
    FSUB_REMOVED = '✅ ʀᴇᴍᴏᴠᴇᴅ.'
    FSUB_NOT_ADDED = "ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ ᴡᴀꜱɴ'ᴛ ᴀᴅᴅᴇᴅ ᴡɪᴛʜ /fsub (ᴄʜᴀɴɴᴇʟꜱ ꜰʀᴏᴍ FSUB_CHANNELS ᴍᴜꜱᴛ ʙᴇ ʀᴇᴍᴏᴠᴇᴅ ᴛʜᴇʀᴇ)."
    FSUB_NEED_ADMIN = '❌ ᴍᴀᴋᴇ ᴛʜᴇ ʙᴏᴛ ᴀɴ ᴀᴅᴍɪɴ ᴏꜰ ᴛʜᴀᴛ ᴄʜᴀɴɴᴇʟ ꜰɪʀꜱᴛ ({error}).'
    FSUB_ADDED = '✅ ᴀᴅᴅᴇᴅ <b>{title}</b> ({kind}).'
    FSUB_PUBLIC = 'ᴘᴜʙʟɪᴄ ʟɪɴᴋ'
    FSUB_REQUEST = 'ʀᴇǫᴜᴇꜱᴛ-ᴛᴏ-ᴊᴏɪɴ ʟɪɴᴋ'

    # ────────── Premium management ──────────
    APPROVED_BY = '✅ ᴀᴘᴘʀᴏᴠᴇᴅ ʙʏ {who}'
    REJECTED_BY = '⛔ ʀᴇᴊᴇᴄᴛᴇᴅ ʙʏ {who}'
    PROOF_ADMIN_TXT = """<b>#𝐏𝐀𝐘𝐌𝐄𝐍𝐓

👤 ɴᴀᴍᴇ : {mention}
🆔 ɪᴅ : <code>{user_id}</code>
📦 ᴘʟᴀɴ : {days} ᴅᴀʏꜱ · ₹{amount}</b>"""
    PREMIUM_LOG_TXT = """<b>#Pʀᴇᴍɪᴜᴍ_Aᴅᴅᴇᴅ

👤 ᴜꜱᴇʀ : {mention}
🆔 ɪᴅ : <code>{user_id}</code>
📅 +{days} ᴅᴀʏꜱ ᴠɪᴀ {source}
⌛ ᴜɴᴛɪʟ : <code>{until}</code></b>"""
    PREMIUM_USERS_TXT = """<b>💎 ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀꜱ</b> ({count})

{lines}"""
    PREMIUM_USERS_LINE = '• <code>{user_id}</code> ᴜɴᴛɪʟ {until}'
    ADDPREMIUM_USAGE = 'ᴜꜱᴀɢᴇ : /addpremium <code>user_id days</code>'
    ADDPREMIUM_USER = '<b>🎉 ʏᴏᴜ ɴᴏᴡ ʜᴀᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴜɴᴛɪʟ <code>{until}</code></b>'
    ADDPREMIUM_DONE = '✅ ᴘʀᴇᴍɪᴜᴍ ᴜɴᴛɪʟ {until}.'
    REMOVEPREMIUM_USAGE = 'ᴜꜱᴀɢᴇ : /removepremium <code>user_id</code>'
    REMOVEPREMIUM_DONE = '✅ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ ʀᴇᴍᴏᴠᴇᴅ.'
    REMOVEPREMIUM_NONE = 'ᴛʜᴇʏ ʜᴀᴅ ɴᴏ ᴘʀᴇᴍɪᴜᴍ.'
    GENCODE_USAGE = 'ᴜꜱᴀɢᴇ : /gencode <code>days [count]</code>'
    GENCODE_MIN = 'ᴅᴀʏꜱ ᴀɴᴅ ᴄᴏᴜɴᴛ ᴍᴜꜱᴛ ʙᴇ ᴀᴛ ʟᴇᴀꜱᴛ 1.'
    GENCODE_TXT = """<b>🎟 {days}-ᴅᴀʏ ᴄᴏᴅᴇꜱ (ꜱɪɴɢʟᴇ ᴜꜱᴇ) :</b>

{codes}"""
    REFUND_USAGE = 'ᴜꜱᴀɢᴇ : /refund <code>user_id</code> (ʀᴇꜰᴜɴᴅꜱ ᴛʜᴇɪʀ ʟᴀꜱᴛ ꜱᴛᴀʀꜱ ᴘᴀʏᴍᴇɴᴛ)'
    REFUND_NONE = 'ɴᴏ ᴘᴀɪᴅ ꜱᴛᴀʀꜱ ᴘᴀʏᴍᴇɴᴛ ꜰᴏᴜɴᴅ ꜰᴏʀ ᴛʜᴀᴛ ᴜꜱᴇʀ.'
    REFUND_UNSUPPORTED = "ᴛʜɪꜱ ᴋᴜʀɪɢʀᴀᴍ ᴠᴇʀꜱɪᴏɴ ᴄᴀɴ'ᴛ ʀᴇꜰᴜɴᴅ ꜱᴛᴀʀꜱ; ʀᴇꜰᴜɴᴅ ɪᴛ ꜰʀᴏᴍ @BotFather."
    REFUND_FAILED = '❌ ʀᴇꜰᴜɴᴅ ꜰᴀɪʟᴇᴅ: {error}'
    REFUND_DONE = '✅ ʀᴇꜰᴜɴᴅᴇᴅ ᴀɴᴅ ᴘʀᴇᴍɪᴜᴍ ʀᴇᴍᴏᴠᴇᴅ.'
    SETQR_USAGE = 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴘʜᴏᴛᴏ (ᴏʀ ᴀᴛᴛᴀᴄʜ ᴏɴᴇ) ᴡɪᴛʜ /setqr.'
    SETQR_DONE = '✅ ᴜᴘɪ ǫʀ ꜱᴀᴠᴇᴅ.'

    # ────────── Posters ──────────
    POSTER_USAGE = 'ᴜꜱᴀɢᴇ : /{cmd} <code>Title [year]</code>{extra}'
    POSTER_NEED_PHOTO = 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴘʜᴏᴛᴏ (ᴏʀ ᴀᴛᴛᴀᴄʜ ᴏɴᴇ) ᴡɪᴛʜ ᴛʜᴇ ᴄᴏᴍᴍᴀɴᴅ.'
    POSTER_SAVED = '<b>✅ ᴘᴏꜱᴛᴇʀ ꜱᴀᴠᴇᴅ ꜰᴏʀ {title}</b>'
    POSTER_BLOCKED = '✅ ᴛᴍᴅʙ ɪᴍᴀɢᴇ ʙʟᴏᴄᴋᴇᴅ ꜰᴏʀ ᴛʜɪꜱ ᴛɪᴛʟᴇ; ᴛʜᴇ ᴅᴇꜰᴀᴜʟᴛ ᴘᴏꜱᴛᴇʀ ɪꜱ ᴜꜱᴇᴅ.'
    POSTER_REMOVED = '✅ ᴏᴠᴇʀʀɪᴅᴇ ʀᴇᴍᴏᴠᴇᴅ.'
    POSTER_NO_OVERRIDE = 'ɴᴏ ᴏᴠᴇʀʀɪᴅᴇ ꜰᴏʀ ᴛʜᴀᴛ ᴛɪᴛʟᴇ.'
    SETPOSTER_EXTRA = ' (ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴘʜᴏᴛᴏ, ᴏʀ ꜱᴇɴᴅ ᴛʜᴇ ᴘʜᴏᴛᴏ ᴡɪᴛʜ ᴛʜɪꜱ ᴄᴀᴘᴛɪᴏɴ)'
    NOPOSTER_EXTRA = ' — ꜱᴛᴏᴘ ᴜꜱɪɴɢ ᴛᴍᴅʙ ɪᴍᴀɢᴇꜱ ꜰᴏʀ ᴛʜɪꜱ ᴛɪᴛʟᴇ'
    DELPOSTER_EXTRA = ' — ʀᴇᴍᴏᴠᴇ ᴀʟʟ ᴏᴠᴇʀʀɪᴅᴇꜱ ꜰᴏʀ ᴛʜɪꜱ ᴛɪᴛʟᴇ'
    TMDB_EXTRA = ' — ᴘɪᴄᴋ ᴛʜᴇ ᴄᴏʀʀᴇᴄᴛ ᴛᴍᴅʙ ᴇɴᴛʀʏ ꜰᴏʀ ᴀ ᴛɪᴛʟᴇ'
    TMDB_NO_KEY = 'TMDB_API_KEY ɪꜱ ɴᴏᴛ ꜱᴇᴛ.'
    TMDB_NOTHING = 'ᴛᴍᴅʙ ꜰᴏᴜɴᴅ ɴᴏᴛʜɪɴɢ ꜰᴏʀ ᴛʜᴀᴛ ᴛɪᴛʟᴇ.'
    TMDB_PICK = '<b>ᴘɪᴄᴋ ᴛʜᴇ ʀɪɢʜᴛ ᴇɴᴛʀʏ ꜰᴏʀ {title} 👇</b>'
    TMDB_EXPIRED = 'ᴇxᴘɪʀᴇᴅ. ʀᴜɴ /tmdb ᴀɢᴀɪɴ.'
    TMDB_SAVED = '<b>✅ {title} ɴᴏᴡ ᴜꜱᴇꜱ ᴛᴍᴅʙ “{picked}” ({year}).</b>'
    DEFAULT_POSTER_USAGE = 'ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴘʜᴏᴛᴏ (ᴏʀ ᴀᴛᴛᴀᴄʜ ᴏɴᴇ) ᴡɪᴛʜ /setdefaultposter.'
    DEFAULT_POSTER_SAVED = '✅ ᴅᴇꜰᴀᴜʟᴛ ᴘᴏꜱᴛᴇʀ ꜱᴀᴠᴇᴅ.'

    # ────────── Welcome / About editor ──────────
    SET_USAGE = "ᴜꜱᴀɢᴇ : /set{kind} <code>text</code> (HTML ᴀʟʟᴏᴡᴇᴅ, <code>{{name}}</code> = ᴜꜱᴇʀ'ꜱ ɴᴀᴍᴇ), ᴏʀ ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ/ᴘʜᴏᴛᴏ ᴡɪᴛʜ ᴛʜᴇ ᴄᴏᴍᴍᴀɴᴅ."
    BLOCK_SAVED = '✅ {kind} ᴍᴇꜱꜱᴀɢᴇ ꜱᴀᴠᴇᴅ. ᴘʀᴇᴠɪᴇᴡ :'
    ADDBUTTON_USAGE = 'ᴜꜱᴀɢᴇ : /addbutton <code>welcome|about Label | https://url</code>'
    ADDBUTTON_URL = 'ᴛʜᴇ ᴜʀʟ ᴍᴜꜱᴛ ꜱᴛᴀʀᴛ ᴡɪᴛʜ ʜᴛᴛᴘꜱ://'
    BUTTON_ADDED = '✅ ʙᴜᴛᴛᴏɴ ᴀᴅᴅᴇᴅ.'
    DELBUTTONS_USAGE = 'ᴜꜱᴀɢᴇ : /delbuttons <code>welcome|about</code>'
    BUTTONS_REMOVED = '✅ ʙᴜᴛᴛᴏɴꜱ ʀᴇᴍᴏᴠᴇᴅ.'
    RESET_DONE = '✅ ʙᴀᴄᴋ ᴛᴏ ᴛʜᴇ ᴅᴇꜰᴀᴜʟᴛ ᴍᴇꜱꜱᴀɢᴇ.'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 6 — BUTTON LABELS
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── All buttons ──────────
    BTN_ADD_GROUP = '🔰 ᴀᴅᴅ ᴍᴇ ᴛᴏ ʏᴏᴜʀ ɢʀᴏᴜᴘ 🔰'
    BTN_UPDATES = '🍁 ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ 🍁'
    BTN_SUPPORT = '💬 ꜱᴜᴘᴘᴏʀᴛ'
    BTN_HELP = 'ʜᴇʟᴘ 📢'
    BTN_SEARCH = '🔍 ꜱᴇᴀʀᴄʜ'
    BTN_SOURCE = '🧑‍💻 ꜱᴏᴜʀᴄᴇ ᴄᴏᴅᴇ'
    BTN_REPO = 'ꜱʜᴀᴅᴏᴡ xꜰɪʟᴛᴇʀ'
    SOURCE_TXT = """<b>ՏOᑌᖇᑕᗴ ᑕOᗪᗴ : 👇

This Is An Open-Source Project. You Can Use It Freely, But Selling The Source Code Is Strictly Prohibited.

ꜱᴏᴜʀᴄᴇ ᴄᴏᴅᴇ ʜᴇʀᴇ ◉› :</b>"""
    BTN_ABOUT = 'ᴀʙᴏᴜᴛ 📖'
    BTN_TOP = 'ᴛᴏᴘ ꜱᴇᴀʀᴄʜɪɴɢ ⭐'
    BTN_UPGRADE = 'ᴜᴘɢʀᴀᴅᴇ 🎟'
    BTN_DISCLAIMER = '⚠️ ᴅɪꜱᴄʟᴀɪᴍᴇʀ'
    BTN_INSTAGRAM = '📸 ɪɴꜱᴛᴀɢʀᴀᴍ'
    BTN_YOUTUBE = '▶️ ʏᴏᴜᴛᴜʙᴇ'
    BTN_BACK = '⋞ ʙᴀᴄᴋ'
    BTN_CLOSE = '✖️ ᴄʟᴏꜱᴇ'
    BTN_REMOVE_ADS = 'ʀᴇᴍᴏᴠᴇ ᴀᴅꜱ'
    BTN_SEND_ALL = 'Sᴇɴᴅ Aʟʟ'
    BTN_PREV = '⋞ ʙᴀᴄᴋ'
    BTN_NEXT = 'ɴᴇxᴛ ⋟'
    BTN_PAGE = 'ᴘᴀɢᴇ {page}'
    BTN_ANY = 'ᴀɴʏ'
    BTN_REQUEST = '📩 ʀᴇǫᴜᴇꜱᴛ ᴛʜɪꜱ'
    BTN_SUBMIT_REQUEST = '📩 ꜱᴜʙᴍɪᴛ ᴀ ʀᴇǫᴜᴇꜱᴛ'
    BTN_CONTACT_ADMIN = '👤 ᴄᴏɴᴛᴀᴄᴛ ᴀᴅᴍɪɴ'
    BTN_REQUEST_HERE = '📝 ʀᴇǫᴜᴇꜱᴛ ʜᴇʀᴇ'
    BTN_GET_FILES = '✅ ᴄʟɪᴄᴋ ʜᴇʀᴇ ᴛᴏ ɢᴇᴛ ꜰɪʟᴇ ✅'
    BTN_GET_FILE_INLINE = '📥 ɢᴇᴛ ꜰɪʟᴇ'
    BTN_WATCH = '🚀 ᴡᴀᴛᴄʜ ᴏɴʟɪɴᴇ 🖥️'
    BTN_DOWNLOAD = '⬇️ ꜰᴀꜱᴛ ᴅᴏᴡɴʟᴏᴀᴅ'
    BTN_JOIN = '📌 ᴊᴏɪɴ {title}'
    BTN_TRY_AGAIN = '♻️ ᴛʀʏ ᴀɢᴀɪɴ ♻️'
    BTN_VERIFY = '♻️ ᴄʟɪᴄᴋ ʜᴇʀᴇ ᴛᴏ ᴠᴇʀɪꜰʏ ♻️'
    BTN_HOW_VERIFY = '⁉️ ʜᴏᴡ ᴛᴏ ᴠᴇʀɪꜰʏ ⁉️'
    BTN_SKIP_PREMIUM = '💎 ꜱᴋɪᴘ ᴡɪᴛʜ ᴘʀᴇᴍɪᴜᴍ'
    BTN_RENEW = '💎 ʀᴇɴᴇᴡ'
    BTN_PLAN = '💎 {days} ᴅᴀʏꜱ · {price}'
    BTN_PAY_UPI = 'ᴜᴘɪ · ₹{amount}'
    BTN_PAY_STARS = '⭐ ꜱᴛᴀʀꜱ · {stars}'
    BTN_APPROVE = '✅ ᴀᴘᴘʀᴏᴠᴇ'
    BTN_REJECT = '⛔ ʀᴇᴊᴇᴄᴛ'
    BTN_REMOVE_WORD = '✅ ʀᴇᴍᴏᴠᴇ ɪᴛ'
    BTN_KEEP_WORD = '⛔ ᴋᴇᴇᴘ ɪᴛ'
    BTN_SEND = '✅ ꜱᴇɴᴅ'
    BTN_CANCEL = '❌ ᴄᴀɴᴄᴇʟ'
    BTN_STOP = '⏹ ꜱᴛᴏᴘ'
    BTN_INDEX_ALL = '✅ ꜱᴛᴀʀᴛ ɪɴᴅᴇxɪɴɢ'
    BTN_LAST_N = '🆕 ʟᴀꜱᴛ {count}'
    BTN_DELETE_N = '🗑 ᴅᴇʟᴇᴛᴇ {count}'
    BTN_NOTIFY = '🔔 ɴᴏᴛɪꜰʏ ᴍᴇ ᴡʜᴇɴ ᴀᴠᴀɪʟᴀʙʟᴇ'
    BTN_IMDB = 'IMDʙ'
    BTN_READ_FULL = '📖 ʀᴇᴀᴅ ꜰᴜʟʟ'
    BTN_NOT_IT = 'ɴᴏᴛ ɪᴛ? {title} ({year})'
    BTN_ANY_GENRE = 'ᴀɴʏ ɢᴇɴʀᴇ'
    BTN_MOVIES = '🎬 ᴍᴏᴠɪᴇꜱ'
    BTN_SERIES = '📺 ꜱᴇʀɪᴇꜱ'
    BTN_TAB_ALL = 'ᴀʟʟ'
    BTN_TAB_USER = 'ᴜꜱᴇʀꜱ'
    BTN_TAB_GROUP = 'ɢʀᴏᴜᴘꜱ'
    BTN_TAB_ADMIN = 'ᴀᴅᴍɪɴꜱ'
    BTN_HELP_PREV = '↩ ᴘʀᴇᴠ'
    BTN_HELP_MENU = '↩ ᴍᴇɴᴜ'
    BTN_HELP_NEXT = 'ɴᴇxᴛ ↪'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 7 — POP-UP ALERTS (plain text, 200 characters at most)
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Alerts ──────────
    ALRT_TXT = """ʜᴇʟʟᴏ {name},
ᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ.
ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ʏᴏᴜʀ ᴏᴡɴ..."""
    OWNER_ONLY_ALRT = '‼️ ᴏɴʟʏ ᴛʜᴇ ʙᴏᴛ ᴏᴡɴᴇʀ ᴄᴀɴ ᴅᴏ ᴛʜɪꜱ ‼️'
    NO_MORE_ALRT = '↭ ɴᴏ ᴍᴏʀᴇ ᴘᴀɢᴇꜱ ᴀᴠᴀɪʟᴀʙʟᴇ ↭'
    NOTHING_TO_PICK_ALRT = 'ɴᴏᴛʜɪɴɢ ᴛᴏ ᴄʜᴏᴏꜱᴇ ꜰʀᴏᴍ.'
    NOT_AVAILABLE_ALRT = 'ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ.'
    SEND_ALL_WAIT_ALRT = 'ᴘʟᴇᴀꜱᴇ ᴡᴀɪᴛ ᴀ ᴍᴏᴍᴇɴᴛ ʙᴇꜰᴏʀᴇ ᴜꜱɪɴɢ ꜱᴇɴᴅ ᴀʟʟ ᴀɢᴀɪɴ.'
    START_FIRST_ALRT = 'ᴏᴘᴇɴ @{username}, ᴘʀᴇꜱꜱ ꜱᴛᴀʀᴛ, ᴛʜᴇɴ ᴛʀʏ ᴀɢᴀɪɴ.'
    CHECK_PM_ALRT = 'ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘᴍ: ᴏɴᴇ ᴍᴏʀᴇ ꜱᴛᴇᴘ ꜰɪʀꜱᴛ.'
    SENDING_ALL_ALRT = '📤 ꜱᴇɴᴅɪɴɢ {count} ꜰɪʟᴇ(ꜱ) ᴛᴏ ʏᴏᴜʀ ᴘᴍ…'
    SENDING_ALRT = '📤 ꜱᴇɴᴅɪɴɢ…'
    BANNED_ALRT = '🚫 ʏᴏᴜ ᴀʀᴇ ʙᴀɴɴᴇᴅ ꜰʀᴏᴍ ᴜꜱɪɴɢ ᴛʜɪꜱ ʙᴏᴛ.'
    TITLE_UNAVAILABLE_ALRT = "😌 ꜱᴏʀʀʏ, ᴛʜᴀᴛ ᴛɪᴛʟᴇ ɪꜱɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ."
    NOTIFY_ALRT = "🔔 ʏᴏᴜ'ʟʟ ʙᴇ ɴᴏᴛɪꜰɪᴇᴅ ᴡʜᴇɴ “{title}” ɪꜱ ᴀᴠᴀɪʟᴀʙʟᴇ."
    REQUESTS_OFF_ALRT = 'ʀᴇǫᴜᴇꜱᴛꜱ ᴀʀᴇ ᴛᴜʀɴᴇᴅ ᴏꜰꜰ ʀɪɢʜᴛ ɴᴏᴡ.'
    REQUEST_SENT_ALRT = 'ʀᴇǫᴜᴇꜱᴛ ꜱᴇɴᴛ ✅'
    REQUEST_FORMAT_ALRT = '✍️ ꜱᴇɴᴅ ɪᴛ ʟɪᴋᴇ ᴛʜɪꜱ: /request Mᴏᴠɪᴇ Nᴀᴍᴇ 2023'
    SAVED_ALRT = 'ꜱᴀᴠᴇᴅ ✅'
    DONE_ALRT = 'ᴅᴏɴᴇ ✅'
    STARTED_ALRT = 'ꜱᴛᴀʀᴛᴇᴅ ✅'
    HANDLED_ALRT = 'ᴀʟʀᴇᴀᴅʏ ʜᴀɴᴅʟᴇᴅ.'
    EXPIRED_ADMIN_ALRT = 'ᴛʜɪꜱ ʀᴇǫᴜᴇꜱᴛ ᴇxᴘɪʀᴇᴅ ᴏʀ ᴡᴀꜱ ᴀʟʀᴇᴀᴅʏ ᴜꜱᴇᴅ.'
    STOPPING_ALRT = 'ꜱᴛᴏᴘᴘɪɴɢ ᴀꜰᴛᴇʀ ᴛʜɪꜱ ʙᴀᴛᴄʜ…'
    MAINTENANCE_ALRT = '🛑 ᴛʜᴇ ʙᴏᴛ ɪꜱ ᴜɴᴅᴇʀ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ. ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ.'
    PREMIUM_OFF_ALRT = "ᴘʀᴇᴍɪᴜᴍ ɪꜱɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ʀɪɢʜᴛ ɴᴏᴡ."
    PLAN_GONE_ALRT = 'ᴛʜᴀᴛ ᴘʟᴀɴ ɴᴏ ʟᴏɴɢᴇʀ ᴇxɪꜱᴛꜱ.'
    UPI_OFF_ALRT = "ᴜᴘɪ ɪꜱɴ'ᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ꜰᴏʀ ᴛʜɪꜱ ᴘʟᴀɴ."
    OLD_ALRT_TXT = """ʜᴇʏ {name},
ʏᴏᴜ ᴀʀᴇ ᴜꜱɪɴɢ ᴏɴᴇ ᴏꜰ ᴍʏ ᴏʟᴅ ᴍᴇꜱꜱᴀɢᴇꜱ, 
ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ ʀᴇǫᴜᴇꜱᴛ ᴀɢᴀɪɴ."""
    NT_ADMIN_ALRT_TXT = '‼️ ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀɴ ᴀᴅᴍɪɴ ɪɴ ᴛʜɪꜱ ɢʀᴏᴜᴘ ‼️'
    TOP_ALRT_MSG = 'ꜱᴇᴀʀᴄʜɪɴɢ ᴍʏ ᴅᴀᴛᴀʙᴀꜱᴇ...'

    # ══════════════════════════════════════════════════════════════════════════
    #  PART 8 — TECHNICAL (rarely needs changes)
    # ══════════════════════════════════════════════════════════════════════════

    # ────────── Console logo ──────────
    LOGO = r"""
    ░█████╗░██╗███╗░░██╗███████╗██╗░░░██╗███████╗██████╗░░██████╗███████╗
    ██╔══██╗██║████╗░██║██╔════╝██║░░░██║██╔════╝██╔══██╗██╔════╝██╔════╝
    ██║░░╚═╝██║██╔██╗██║█████╗░░╚██╗░██╔╝█████╗░░██████╔╝╚█████╗░█████╗░░
    ██║░░██╗██║██║╚████║██╔══╝░░░╚████╔╝░██╔══╝░░██╔══██╗░╚═══██╗██╔══╝░░
    ╚█████╔╝██║██║░╚███║███████╗░░╚██╔╝░░███████╗██║░░██║██████╔╝███████╗
    ░╚════╝░╚═╝╚═╝░░╚══╝╚══════╝░░░╚═╝░░░╚══════╝╚═╝░░╚═╝╚═════╝░╚══════╝

    𝙱𝙾𝚃 𝚆𝙾𝚁𝙺𝙸𝙽𝙶 𝙿𝚁𝙾𝙿𝙴𝚁𝙻𝚈....
    """

    # ────────── Warnings sent to the owner ──────────
    ALERT_TXT = '⚠️ {text}'
    ALERT_FSUB_UNUSABLE = 'ꜰᴏʀᴄᴇ-ꜱᴜʙꜱᴄʀɪʙᴇ ᴄʜᴀɴɴᴇʟ {chat_id} ɪꜱ ᴜɴᴜꜱᴀʙʟᴇ ({error}). ᴍᴀᴋᴇ ᴛʜᴇ ʙᴏᴛ ᴀɴ ᴀᴅᴍɪɴ ᴛʜᴇʀᴇ ᴡɪᴛʜ ɪɴᴠɪᴛᴇ ʀɪɢʜᴛꜱ.'
    ALERT_FSUB_CHECK = 'ᴄᴀɴɴᴏᴛ ᴄʜᴇᴄᴋ ᴍᴇᴍʙᴇʀꜱʜɪᴘ ɪɴ {chat_id} ({error}); ʟᴇᴛᴛɪɴɢ ᴜꜱᴇʀꜱ ᴛʜʀᴏᴜɢʜ.'
    ALERT_SHORTENER_CONFIG = 'ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ɪꜱ ᴏɴ ʙᴜᴛ SHORTENER_SITE ᴏʀ SHORTENER_API ɪꜱ ᴍɪꜱꜱɪɴɢ, ꜱᴏ ᴜꜱᴇʀꜱ ᴀʀᴇ ʟᴇᴛ ᴛʜʀᴏᴜɢʜ.'
    ALERT_SHORTENER_DOWN = 'ᴛʜᴇ ᴜʀʟ ꜱʜᴏʀᴛᴇɴᴇʀ ᴅɪᴅ ɴᴏᴛ ᴀɴꜱᴡᴇʀ, ꜱᴏ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ɪꜱ ʙᴇɪɴɢ ꜱᴋɪᴘᴘᴇᴅ. ᴄʜᴇᴄᴋ SHORTENER_SITE / SHORTENER_API.'

    # ────────── Streaming web page ──────────
    WEB_BAD_LINK = 'This link is invalid or has expired.'
    WEB_NOT_FOUND = 'File not found.'
    WEB_SOURCE_GONE = 'The source message is gone.'
    WEB_EMPTY = 'Empty file.'
    WEB_BUSY = 'Too many streams right now. Try again shortly.'
    WEB_DOWNLOAD = '⬇️ Download'
    WEB_HINT = "If it doesn't play, your browser may not support this format: use Download and open it in a media player."
