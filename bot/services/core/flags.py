"""Settings the owner can change at runtime from /botsettings (stored in the database)."""
from __future__ import annotations

from bot.Script import script
from bot.services.chat.fonts import FONTS

# key -> (button label, kind). Only features that exist are listed.
_KINDS: dict[str, str] = {
    "maintenance": "bool",
    "fsub": "bool",
    "fsub_auto_approve": "bool",
    "verification": "bool",
    "premium": "bool",
    "premium_upi": "bool",
    "premium_stars": "bool",
    "referrals": "bool",
    "redeem_codes": "bool",
    "expiry_reminders": "bool",
    "send_all": "bool",
    "filters_on": "bool",
    "imdb": "bool",
    "imdb_plot_mode": "cycle",
    "inline_search": "bool",
    "stream": "bool",
    "download": "bool",
    "pm_search": "bool",
    "pm_auto_delete": "bool",
    "record_requests": "bool",
    "notify_requests": "bool",
    "link_results": "bool",
    "button_mode": "bool",
    "colored_buttons": "bool",
    "rich_messages": "bool",
    "dedupe_old_files": "bool",
    "learn_bad_words": "bool",
    "top_poster": "bool",
    "landscape_poster": "bool",
    "protect_content": "bool",
    "digest_default": "cycle",
    "latest_default": "cycle",
    "release_default": "cycle",
    "result_font": "cycle",
}
TOGGLES: dict[str, tuple[str, str]] = {key: (script.TOGGLE_LABELS[key], kind) for key, kind in _KINDS.items()}
CYCLES = {"result_font": FONTS,
          "digest_default": ("off", "daily", "weekly", "monthly"),
          "latest_default": ("off", "daily", "weekly", "monthly"),
          "release_default": ("off", "daily", "weekly", "monthly"),
          "imdb_plot_mode": ("card", "telegraph")}


class Flags:
    """Runtime overrides on top of Config; unknown names fall through to the Config."""

    def __init__(self, cfg, stored: dict | None = None) -> None:
        self._cfg = cfg
        stored = stored or {}
        self._values = {k: stored.get(k, getattr(cfg, k)) for k in TOGGLES}

    def __getattr__(self, name: str):
        values = self.__dict__.get("_values", {})
        return values[name] if name in values else getattr(self.__dict__["_cfg"], name)

    def set(self, key: str, value) -> None:
        if key not in TOGGLES:
            raise KeyError(key)
        self._values[key] = value

    def toggled(self, key: str):
        """Next value when the owner presses the button for `key`."""
        if key in CYCLES:
            order = CYCLES[key]
            cur = self._values[key]
            return order[(order.index(cur) + 1) % len(order)] if cur in order else order[0]
        return not self._values[key]
