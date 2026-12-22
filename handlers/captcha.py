import asyncio
import random

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ChatMemberHandler, ContextTypes, MessageHandler, filters

from config import CAPTCHA_TIMEOUT, MAIN_GC_ID, WEB_BASE_URL
from db.captchas import (
    create_captcha,
    get_captcha_by_token,
    get_pending_captcha,
    ip_used_by_other,
    mark_solved,
)
from db.settings import get_captcha_mode
from utils.helpers import send_ephemeral
from utils.keyboards import Btn, SUCCESS, kb


def _gen_number() -> int:
    return random.randint(100000, 999999)


async def _kick(bot, chat_id: int, user_id: int):
    try:
        await bot.ban_chat_member(chat_id, user_id)
    except Exception:
        pass


async def on_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if not chat or chat.id != MAIN_GC_ID:
        return
    mode = await get_captcha_mode()
    if mode == "off":
        return

    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        await _start_captcha(context.bot, chat.id, member, mode)


async def _start_captcha(bot, chat_id: int, member, mode: str):
    number = _gen_number()
    doc = await create_captcha(member.id, chat_id, number, mode, CAPTCHA_TIMEOUT)
    token = doc["token"]
    url = f"{WEB_BASE_URL}/captcha/{token}"

    try:
        await send_ephemeral(
            bot, chat_id, member.id,
            f"\U0001F510 <b>{member.first_name}</b>, please solve the captcha to stay in the group.\n"
            f"Open: {url}",
            reply_markup=kb([[Btn("Verify now", url=url, style=SUCCESS)]]),
        )
    except Exception:
        await bot.send_message(
            chat_id,
            f"\U0001F510 {member.mention_html()}, please solve the captcha to stay in the group.\n{url}",
            parse_mode=ParseMode.HTML,
        )

    asyncio.create_task(
        _wait_and_enforce(bot, chat_id, member.id, member.first_name, token, mode)
    )


async def _wait_and_enforce(bot, chat_id: int, user_id: int, name: str, token: str, mode: str):
    await asyncio.sleep(CAPTCHA_TIMEOUT + 2)
    doc = await get_captcha_by_token(token)
    if not doc:
        return
    if doc.get("solved"):
        if mode == "number_ip" and doc.get("ip"):
            if await ip_used_by_other(doc["ip"], user_id):
                await _kick(bot, chat_id, user_id)
        return
    await _kick(bot, chat_id, user_id)


async def number_only_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if not chat or chat.id != MAIN_GC_ID:
        return
    mode = await get_captcha_mode()
    if mode not in ("number", "number_ip"):
        return
    user = update.effective_user
    if not user:
        return

    pending = await get_pending_captcha(user.id, chat.id)
    if not pending:
        return

    text = (update.message.text or "").strip()
    if text == pending["number"]:
        await mark_solved(pending["token"])
        try:
            await send_ephemeral(context.bot, chat.id, user.id, "\u2705 Verified.")
        except Exception:
            pass
        try:
            await update.message.delete()
        except Exception:
            pass
    else:
        try:
            await update.message.delete()
        except Exception:
            pass
        try:
            await send_ephemeral(context.bot, chat.id, user.id,
                                 "\u274C Wrong code. Try again.")
        except Exception:
            pass


def register(app):
    app.add_handler(ChatMemberHandler(on_new_member, ChatMemberHandler.CHAT_MEMBER))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, number_only_answer))
