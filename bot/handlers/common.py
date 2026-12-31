"""Small helpers shared by several handler modules."""
from __future__ import annotations

from pyrogram import enums

from bot.context import AppContext


async def is_chat_admin(ctx: AppContext, client, chat_id: int, user_id: int) -> bool:
    """Bot owners, or owners/admins of the group."""
    if ctx.is_admin(user_id):
        return True
    try:
        member = await client.get_chat_member(chat_id, user_id)
    except Exception:
        return False
    return member.status in (enums.ChatMemberStatus.OWNER, enums.ChatMemberStatus.ADMINISTRATOR)
