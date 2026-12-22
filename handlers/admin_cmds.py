from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import CommandHandler, ContextTypes

from config import ADMIN_GC_ID, MAIN_GC_ID, OWNER_IDS
from db.admins import is_admin, list_admins
from db.tickets import (
    get_ticket,
    get_ticket_by_admin_msg,
    list_pending_tickets,
    stats,
    update_status,
)
from utils.helpers import fmt_time
from utils.i18n import t
from utils.keyboards import Btn, DANGER, SUCCESS, kb


async def cmd_adminlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id not in (ADMIN_GC_ID, MAIN_GC_ID):
        return
    admins = await list_admins()
    owners_txt = "\n".join(f"\u2022 <code>{o}</code>" for o in OWNER_IDS) or "\u2014"
    admins_txt = "\n".join(f"\u2022 <code>{a}</code>" for a in admins) or "\u2014"
    body = await t(update.effective_user.id, "adminlist_body",
                   owners=owners_txt, admins=admins_txt)
    await update.message.reply_text(
        f"<b>{await t(update.effective_user.id, 'adminlist_title')}</b>\n\n{body}",
        parse_mode=ParseMode.HTML,
    )


async def cmd_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id not in (ADMIN_GC_ID, MAIN_GC_ID):
        return
    if not await is_admin(update.effective_user.id):
        return
    tickets = await list_pending_tickets()
    if not tickets:
        await update.message.reply_text(await t(update.effective_user.id, "admin_no_pending"))
        return
    rows = []
    for tk in tickets:
        label = await t(update.effective_user.id, "pending_row",
                        tid=tk["ticket_id"], time=fmt_time(tk.get("created_at")))
        rows.append([Btn(label, callback_data=f"ticket:detail:{tk['ticket_id']}", style=DANGER)])
    await update.message.reply_text(
        await t(update.effective_user.id, "pending_title"),
        reply_markup=kb(rows),
    )


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id not in (ADMIN_GC_ID, MAIN_GC_ID):
        return
    if not await is_admin(update.effective_user.id):
        return
    s = await stats()
    body = await t(update.effective_user.id, "stats_body",
                   today=s["today"], total=s["total"], pending=s["pending"],
                   open=s["open"], solved=s["solved"], rejected=s["rejected"])
    await update.message.reply_text(
        f"<b>{await t(update.effective_user.id, 'stats_title')}</b>\n\n{body}",
        parse_mode=ParseMode.HTML,
    )


async def cmd_solved(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id != ADMIN_GC_ID:
        return
    if not await is_admin(update.effective_user.id):
        return

    tid = None
    args = context.args or []
    if args:
        tid = args[0]
    elif update.message.reply_to_message:
        tk = await get_ticket_by_admin_msg(chat.id, update.message.reply_to_message.message_id)
        if tk:
            tid = tk["ticket_id"]

    if not tid:
        await update.message.reply_text(await t(update.effective_user.id, "solved_usage"))
        return
    tk = await get_ticket(tid)
    if not tk:
        await update.message.reply_text(await t(update.effective_user.id, "solved_not_found"))
        return

    await update_status(tid, "solved")
    user_id = tk["user_id"]

    rows = [
        [Btn(await t(user_id, "user_ticket_solved_buttons_raise"),
             callback_data="support:raise", style=SUCCESS)],
        [Btn(await t(user_id, "user_ticket_solved_buttons_my"),
             callback_data="support:mytickets", style=SUCCESS)],
    ]
    await context.bot.send_message(
        user_id,
        await t(user_id, "user_ticket_solved", tid=tid),
        reply_markup=kb(rows),
    )
    await update.message.reply_text(await t(update.effective_user.id, "solved_done", tid=tid))


async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id != MAIN_GC_ID:
        return
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text(await t(update.effective_user.id, "admin_only"))
        return
    args = context.args or []
    target_id = None
    if update.message.reply_to_message:
        target_id = update.message.reply_to_message.from_user.id
    elif args:
        try:
            target_id = int(args[0])
        except ValueError:
            target_id = None
    if not target_id:
        await update.message.reply_text(await t(update.effective_user.id, "ban_usage"))
        return
    try:
        await context.bot.ban_chat_member(chat.id, target_id)
        await update.message.reply_text(await t(update.effective_user.id, "ban_done", uid=target_id))
    except Exception as e:
        await update.message.reply_text(f"failed: {e}")


async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id != MAIN_GC_ID:
        return
    if not await is_admin(update.effective_user.id):
        await update.message.reply_text(await t(update.effective_user.id, "admin_only"))
        return
    args = context.args or []
    if not args:
        await update.message.reply_text(await t(update.effective_user.id, "unban_usage"))
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text(await t(update.effective_user.id, "unban_usage"))
        return
    try:
        await context.bot.unban_chat_member(chat.id, target_id)
        await update.message.reply_text(await t(update.effective_user.id, "unban_done", uid=target_id))
    except Exception as e:
        await update.message.reply_text(f"failed: {e}")


async def cmd_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.id != MAIN_GC_ID:
        return
    if not await is_admin(update.effective_user.id):
        return
    if not update.message.reply_to_message:
        await update.message.reply_text(await t(update.effective_user.id, "del_usage"))
        return
    try:
        await context.bot.delete_message(chat.id, update.message.reply_to_message.message_id)
        await update.message.delete()
    except Exception:
        pass


def register(app):
    app.add_handler(CommandHandler("adminlist", cmd_adminlist))
    app.add_handler(CommandHandler("pending", cmd_pending))
    app.add_handler(CommandHandler("stats", cmd_stats))
    app.add_handler(CommandHandler("solved", cmd_solved))
    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler("del", cmd_del))
