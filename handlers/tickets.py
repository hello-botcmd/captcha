from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, MessageHandler, filters

from config import ADMIN_GC_ID
from db.admins import is_admin
from db.flows import clear_flow, get_flow, set_flow
from db.relays import record_relay
from db.tickets import (
    attach_admin_msg,
    create_ticket,
    get_active_ticket_for_user,
    get_ticket,
    list_user_tickets,
    update_status,
)
from utils.helpers import fmt_time
from utils.i18n import t
from utils.keyboards import Btn, DANGER, SUCCESS, kb

TYPE_LABELS = {
    "muteban": "type_mute_ban",
    "fraud": "type_fraud_scam",
    "other": "type_other",
}


async def handle_support_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    user = update.effective_user

    if data == "support:raise":
        active = await get_active_ticket_for_user(user.id)
        if active:
            await query.edit_message_text(
                await t(user.id, "active_ticket_exists", ticket_id=active["ticket_id"])
            )
            return
        await set_flow(user.id, "raise_ticket")
        rows = [
            [Btn(await t(user.id, "type_mute_ban"), callback_data="type:muteban", style=DANGER)],
            [Btn(await t(user.id, "type_fraud_scam"), callback_data="type:fraud", style=DANGER)],
            [Btn(await t(user.id, "type_other"), callback_data="type:other", style=SUCCESS)],
            [Btn(await t(user.id, "back"), callback_data="menu:support", style=DANGER)],
        ]
        await query.edit_message_text(
            await t(user.id, "ticket_type_title"), reply_markup=kb(rows)
        )
        return

    if data == "support:mytickets":
        await _show_my_tickets(update, context)
        return


async def _show_my_tickets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    tickets = await list_user_tickets(user.id)
    if not tickets:
        await update.callback_query.edit_message_text(
            await t(user.id, "empty_tickets"),
            reply_markup=kb([[Btn(await t(user.id, "back"),
                                  callback_data="menu:support", style=DANGER)]]),
        )
        return

    rows = []
    for tk in tickets[:25]:
        solved = tk["status"] == "solved"
        label_key = "btn_solved" if solved else "btn_unsolved"
        label = await t(
            user.id, label_key,
            tid=tk["ticket_id"],
            type=await t(user.id, TYPE_LABELS.get(tk["issue_type"], "type_other")),
            status=await t(user.id, f"status_{tk['status']}"),
        )
        rows.append([Btn(label, callback_data=f"ticket:detail:{tk['ticket_id']}",
                         style=SUCCESS if solved else DANGER)])
    rows.append([Btn(await t(user.id, "back"), callback_data="menu:support", style=DANGER)])
    await update.callback_query.edit_message_text(
        await t(user.id, "tickets_title"), reply_markup=kb(rows)
    )


async def handle_type_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    issue_type = query.data.split(":", 1)[1]
    if issue_type not in TYPE_LABELS:
        return
    await set_flow(user.id, "awaiting_description", {"issue_type": issue_type})
    await query.edit_message_text(await t(user.id, "explain_issue"))


async def handle_ticket_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    parts = query.data.split(":")
    if len(parts) < 3:
        return
    action, tid = parts[1], parts[2]

    if action == "detail":
        tk = await get_ticket(tid)
        if not tk or tk["user_id"] != user.id:
            await query.edit_message_text(await t(user.id, "error_generic"))
            return
        text = await t(
user.id, "ticket_detail",
            tid=tk["ticket_id"],
            type=await t(user.id, TYPE_LABELS.get(tk["issue_type"], "type_other")),
            status=await t(user.id, f"status_{tk['status']}"),
            raised=fmt_time(tk.get("created_at")),
            solved=fmt_time(tk.get("solved_at")),
            desc=tk["description"],
        )
        rows = [[Btn(await t(user.id, "back"), callback_data="support:mytickets", style=DANGER)]]
        await query.edit_message_text(text, reply_markup=kb(rows))
    elif action == "list":
        await _show_my_tickets(update, context)


async def handle_accept(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    admin = update.effective_user
    tid = query.data.split(":", 1)[1]

    if not await is_admin(admin.id):
        await query.answer(await t(admin.id, "admin_only"), show_alert=True)
        return

    tk = await get_ticket(tid)
    if not tk or tk["status"] != "pending":
        await query.answer("Not pending", show_alert=True)
        return

    await update_status(tid, "open", admin.id)
    await context.bot.send_message(
        tk["user_id"],
        await t(tk["user_id"], "user_ticket_accepted", tid=tid),
    )

    suffix = await t(admin.id, "admin_accepted",
                     admin=(f"@{admin.username}" if admin.username else admin.first_name))
    try:
        await query.edit_message_text(
            (query.message.text or "") + f"\n\n\u2705 {suffix}",
            parse_mode=ParseMode.HTML,
        )
    except Exception:
        pass
    await query.answer()


async def handle_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    admin = update.effective_user
    tid = query.data.split(":", 1)[1]

    if not await is_admin(admin.id):
        await query.answer(await t(admin.id, "admin_only"), show_alert=True)
        return

    tk = await get_ticket(tid)
    if not tk or tk["status"] != "pending":
        await query.answer("Not pending", show_alert=True)
        return

    await update_status(tid, "rejected", admin.id)
    await context.bot.send_message(
        tk["user_id"],
        await t(tk["user_id"], "user_ticket_rejected", tid=tid),
    )
    suffix = await t(admin.id, "admin_rejected",
                     admin=(f"@{admin.username}" if admin.username else admin.first_name))
    try:
        await query.edit_message_text(
            (query.message.text or "") + f"\n\n\u274C {suffix}",
            parse_mode=ParseMode.HTML,
        )
    except Exception:
        pass
    await query.answer()


async def dm_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Private-chat text: ticket creation flow + relay of open-ticket messages."""
    user = update.effective_user
    if update.effective_chat.type != "private":
        return

    text = update.message.text or ""
    if not text:
        return

    flow = await get_flow(user.id)
    if flow and flow["flow"] == "awaiting_description":
        issue_type = flow["data"].get("issue_type", "other")
        tk = await create_ticket(
            user_id=user.id,
            username=user.username or "",
            first_name=user.first_name or "",
            issue_type=issue_type,
            description=text,
        )
        await clear_flow(user.id)

        await update.message.reply_text(
            await t(user.id, "ticket_created", ticket_id=tk["ticket_id"])
        )

        header = await t(user.id, "admin_ticket_header", tid=tk["ticket_id"])
        body = await t(
            user.id, "admin_ticket_body",
            type=await t(user.id, TYPE_LABELS.get(issue_type, "type_other")),
            name=user.first_name or "\u2014",
            uid=user.id,
            uname=(f"@{user.username}" if user.username else "\u2014"),
            time=fmt_time(tk["created_at"]),
            desc=text,
        )
        rows = [[
            Btn(await t(user.id, "admin_accept"),
                callback_data=f"accept:{tk['ticket_id']}", style=SUCCESS),
            Btn(await t(user.id, "admin_reject"),
                callback_data=f"reject:{tk['ticket_id']}", style=DANGER),
        ]]
        sent = await context.bot.send_message(
            ADMIN_GC_ID, f"{header}\n{body}", reply_markup=kb(rows), parse_mode=ParseMode.HTML,
        )
        await attach_admin_msg(tk["ticket_id"], ADMIN_GC_ID, sent.message_id)
        try:
            await context.bot.pin_chat_message(ADMIN_GC_ID, sent.message_id, disable_notification=True)
        except Exception:
            pass
        return

    active = await get_active_ticket_for_user(user.id)
    if active and active["status"] == "open":
        prefix = await t(user.id, "relay_to_admin_prefix", tid=active["ticket_id"])
        sent = await context.bot.send_message(
            ADMIN_GC_ID,
            f"{prefix}\n\n{text}",
            parse_mode=ParseMode.HTML,
        )
        await record_relay(ADMIN_GC_ID, sent.message_id, active["ticket_id"], user.id, "user_to_admin")


def register(app):
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, dm_text_handler))
