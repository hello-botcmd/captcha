from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, MessageHandler, filters
from config import ADMIN_GC_ID
from db.relays import find_relay, record_relay
from db.tickets import get_ticket, get_ticket_by_admin_msg
from utils.i18n import t


async def admin_gc_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if not chat or chat.id != ADMIN_GC_ID:
        return
    msg = update.message
    if not msg or not msg.reply_to_message:
        return
    if msg.from_user.is_bot:
        return

    replied = msg.reply_to_message

    relay = await find_relay(chat.id, replied.message_id)
    ticket_id = None
    user_id = None
    if relay and relay["direction"] == "user_to_admin":
        ticket_id = relay["ticket_id"]
        user_id = relay["user_id"]
    else:
        tk = await get_ticket_by_admin_msg(chat.id, replied.message_id)
        if tk:
            ticket_id = tk["ticket_id"]
            user_id = tk["user_id"]

    if not ticket_id or not user_id:
        return

    tk = await get_ticket(ticket_id)
    if not tk or tk["status"] != "open":
        return

    prefix = await t(user_id, "relay_to_user_prefix")
    sent = await context.bot.send_message(
        user_id,
        f"{prefix}\n\n{msg.text or ''}",
        parse_mode=ParseMode.HTML,
    )
    await record_relay(user_id, sent.message_id, ticket_id, user_id, "admin_to_user")


def register(app):
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_gc_handler))
