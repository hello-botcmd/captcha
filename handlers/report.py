# language: Python, file: handlers/report.py, target: python-telegram-bot>=22.7
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import CommandHandler, ContextTypes

from config import ADMIN_GC_ID, MAIN_GC_ID
from utils.helpers import fmt_time, msg_link, now_ist, reply_ephemeral
from utils.i18n import t


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if not chat or chat.id != MAIN_GC_ID:
        return
    msg = update.message
    args = context.args or []
    bot = context.bot

    target = None
    reason = None
    link = None

    if msg.reply_to_message:
        target = msg.reply_to_message.from_user
        reason = " ".join(args).strip() or None
        link = msg_link(msg.chat_id, msg.reply_to_message.message_id)
    elif args:
        try:
            target_id = int(args[0])
        except ValueError:
            await reply_ephemeral(update, await t(update.effective_user.id, "report_usage"))
            return
        try:
            target = await bot.get_chat(target_id)
        except Exception:
            await reply_ephemeral(update, await t(update.effective_user.id, "report_usage"))
            return
        reason = " ".join(args[1:]).strip() or None
        link = f"tg://user?id={target_id}"
    else:
        await reply_ephemeral(update, await t(update.effective_user.id, "report_usage"))
        return

    if not target:
        return

    reporter = update.effective_user
    header = await t(reporter.id, "report_header")
    lines = [
        header,
        await t(reporter.id, "report_reported_id", id=target.id),
        await t(reporter.id, "report_reported_uname",
                uname=(f"@{target.username}" if target.username else "\u2014")),
        await t(reporter.id, "report_reported_name", name=target.first_name or "\u2014"),
        await t(reporter.id, "report_reason", reason=reason or "\u2014"),
        await t(reporter.id, "report_time", time=fmt_time(now_ist())),
        await t(reporter.id, "report_link", link=link),
        f"Reporter: <a href='tg://user?id={reporter.id}'>{reporter.first_name or reporter.id}</a>",
    ]
    await bot.send_message(
        ADMIN_GC_ID, "\n".join(lines),
        parse_mode=ParseMode.HTML, disable_web_page_preview=True,
    )
    await reply_ephemeral(update, await t(reporter.id, "report_received"))


def register(app):
    app.add_handler(CommandHandler("report", cmd_report))
