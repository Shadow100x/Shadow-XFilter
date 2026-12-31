<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:064E3B,50:059669,100:2DD4BF&height=180&section=header&text=Shadow%20XFilter&fontSize=40&fontColor=FFFFFF&fontAlignY=36&desc=High-Performance%20Telegram%20Media%20Indexing%20Bot&descAlignY=58&descAlign=50" width="100%" alt="Header Banner"/>
  <img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=22&duration=3000&pause=800&color=B8860B&center=true&vCenter=true&width=560&height=30&lines=%E2%9A%A1+High-Speed+Bulk+File+Indexing;%F0%9F%94%84+Advanced+Duplicate+Detection;%F0%9F%97%84%EF%B8%8F+Multi-Database+Support;%F0%9F%94%8D+Smart+Spell+Check+and+Suggestions;%F0%9F%94%90+Force+Subscribe+and+3-Step+Verification;%E2%9C%A8+Interactive+Rich+Message+Layout;%F0%9F%9B%A1%EF%B8%8F+Advanced+Admin+Controls;%F0%9F%93%A9+Smart+Media+Request+System;%F0%9F%94%94+Request+Tracking+and+Alerts" alt="High-Speed Bulk File Indexing, Advanced Duplicate Detection, Multi-Database Support, Smart Spell Check and Suggestions, Force Subscribe and 3-Step Verification, Interactive Rich Message Layout, Advanced Admin Controls, Smart Media Request System, Request Tracking and Alerts"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-2563EB?style=for-the-badge&labelColor=475569&logo=python&logoColor=white" alt="Python"><br>
  <img src="https://img.shields.io/badge/Kurigram-2.2.26+-DC2626?style=for-the-badge&labelColor=475569&logo=telegram&logoColor=white" alt="Kurigram"><br>
  <img src="https://img.shields.io/badge/Docker-Ready-0891B2?style=for-the-badge&labelColor=475569&logo=docker&logoColor=white" alt="Docker"><br>
  <img src="https://img.shields.io/badge/MongoDB-Atlas-16A34A?style=for-the-badge&labelColor=475569&logo=mongodb&logoColor=white" alt="MongoDB"><br>
  <img src="https://img.shields.io/badge/License-MIT-C9971C?style=for-the-badge&labelColor=475569" alt="License">
</p>

<p align="center">
  <a href="https://t.me/cineverse10xbot"><img src="https://img.shields.io/badge/🤖%20Demo%20Bot-Telegram-C9971C?style=for-the-badge&labelColor=475569&logo=telegram&logoColor=white" alt="Demo Bot"></a><br>
  <a href="https://t.me/CineVerseSupport"><img src="https://img.shields.io/badge/💬%20Support%20Group-Join-7C3AED?style=for-the-badge&labelColor=475569&logo=telegram&logoColor=white" alt="Support Group"></a><br>
  <a href="https://t.me/CineVerseUpdates10x"><img src="https://img.shields.io/badge/📢%20Updates-Channel-EA580C?style=for-the-badge&labelColor=475569&logo=telegram&logoColor=white" alt="Updates"></a><br>
</p>

---

## 📌 Features Overview

| 🚀 Core Engine | 🛡️ Security & Access | 💎 Management & Perks |
| :--- | :--- | :--- |
| ⚡ **Auto-Filter Engine** (Token-indexed, exact matches first) | 🔐 **Force-Subscription** (Join Request & Public) | 💎 **Premium Membership** (Stars / UPI plans) |
| 🗄️ **Multi-DB Failover** (Up to 10 MongoDB clusters) | 🛡️ **3-Step Verification** (Shortener token gates) | ⚙️ **Group Control** (Layouts, auto-delete & Top 10) |
| 🔍 **Smart Spell Check** (Aliases and fuzzy suggestions) | 🚫 **User & Chat Moderation** (Ban / Unban tools) | 📢 **Mass Broadcast** (Users & connected groups) |
| 🚀 **Bulk Indexing** (Parallel reads with `/setskip`) | 📩 **Media Request System** (Record & manage requests) | ✨ **Rich Message Layout** (Interactive menus) |
| 🔄 **Duplicate Detection** (Same name and size skipped) | 🔔 **Request Alerts** (Notify when available) | 🛠️ **Admin Controls** (Bot settings panel) |
| 🧠 **File-Name Cleaning** (Learns junk words) | 📡 **Update Routing** (New uploads to channels) | 🗓️ **Scheduled Posts** (Top, latest & releases) |
| 🖼️ **Posters & Details** (Landscape artwork, ratings) | 🆕 **Release Explorer** (`/releases` with filters) | 📊 **Top & Latest Lists** (Movies and series) |

---

> [!TIP]
> ### 📂 Seamless 3-Step File Indexing
> 1. **Grant Permissions**: Add your bot as an **Administrator** in your file channel.
> 2. **Auto-Discovery**: Send `/connect <channel_id>`. Every new file posted there is indexed in real time.
> 3. **Manual Batch Indexing**: Forward the newest post of the channel to the bot in PM, or use `/index`.

---

## 🚀 Quick Setup & Deployment

### 1. Local Run
```bash
# Clone the repository
git clone https://github.com/Shadow100x/Shadow-XFilter.git
cd Shadow-XFilter

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env    # then fill in PART 1

# Start the bot
python -m bot
```

### 2. Docker
```bash
docker build -t shadow-xfilter .
docker run --env-file .env -p 8080:8080 shadow-xfilter
```

### 3. Cloud / Render Hosting
1. Fork or push this repository to GitHub.
2. Create a new **Web Service** on [Render](https://render.com).
3. Set Runtime Environment to **Docker**.
4. Add your environment variables and click **Deploy**.

---

## ⚙️ Key Environment Variables

<table>
<tr><th width="22%">Variable</th><th width="10%">Required</th><th width="68%">Description</th></tr>
<tr><td><code>API_ID</code></td><td align="center">Yes</td><td>Telegram API ID from <a href="https://my.telegram.org">my.telegram.org</a></td></tr>
<tr><td><code>API_HASH</code></td><td align="center">Yes</td><td>Telegram API Hash from <a href="https://my.telegram.org">my.telegram.org</a></td></tr>
<tr><td><code>BOT_TOKEN</code></td><td align="center">Yes</td><td>Telegram Bot Token from <a href="https://t.me/BotFather">@BotFather</a></td></tr>
<tr><td><code>ADMINS</code></td><td align="center">Yes</td><td>Telegram User IDs of administrators (space-separated)</td></tr>
<tr><td><code>LOG_CHANNEL</code></td><td align="center">Yes</td><td>Channel ID for activity logs (e.g. <code>-100...</code>)</td></tr>
<tr><td><code>DATABASE_URI</code></td><td align="center">Yes</td><td>MongoDB connection string</td></tr>
<tr><td><code>CHANNELS</code></td><td align="center">No</td><td>Channels to auto-index files from (Bot must be admin)</td></tr>
<tr><td><code>TMDB_API_KEY</code></td><td align="center">No</td><td>Posters, ratings and releases</td></tr>
<tr><td><code>REQUEST_CHANNEL</code></td><td align="center">No</td><td>Where user requests are posted</td></tr>
<tr><td><code>DATABASE_URI2</code> … <code>DATABASE_URI10</code></td><td align="center">No</td><td>Extra databases; files overflow into them</td></tr>
</table>

*(Refer to [.env.example](.env.example) for optional features and [docs/ADVANCED.md](docs/ADVANCED.md) for fine-tuning.)*

---

## 🎮 Essential Commands

| Command | Description | Access |
| :--- | :--- | :---: |
| `/start` | Start the bot & open main menu | Everyone |
| `/help` | Interactive help menu | Everyone |
| `/request` | Request an unavailable title | Everyone |
| `/latest` / `/top` | Recently added and top titles | Everyone |
| `/plan` / `/myplan` | View pricing or check active premium plan | Everyone |
| `/redeem <code>` | Redeem a premium voucher code | Everyone |
| `/settings` | Open group filter & customize settings | Group Admin |
| `/admin_cmds` | All admin commands by category | Admin |
| `/botsettings` | Switch features on or off | Admin |
| `/stats` | View database storage & bot statistics | Admin |
| `/broadcast` | Broadcast a message to users or groups | Admin |
| `/ban` / `/unban` | Manage user ban status | Admin |
| `/send` | Reply to a message to send it to one user | Admin |
| `/requests` | Open requests, most wanted first | Admin |
| `/addpremium` | Grant premium access to a user | Admin |
| `/restart` | Restart the bot process | Admin |

---

## 📜 License

Licensed under the [MIT License](LICENSE).

## Credits

- [𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬 👑](https://t.me/LordShadow10x) (Owner & Developer)
- [Support Group](https://t.me/CineVerseSupport)

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:064E3B,50:059669,100:2DD4BF&height=100&section=footer" width="100%" alt="Footer Banner"/>
</p>
