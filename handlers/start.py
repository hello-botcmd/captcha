from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from db.admins import is_owner
from db.flows import clear_flow
from db.settings import get_channel_link, get_group_link
from db.users import set_lang
from utils.i18n import t
from utils.keyboards import Btn, DANGER, SUCCESS, kb


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if update.effective_chat.type != "private":
        return
    await clear_flow(user.id)
    await _send_main_menu(update, context, edit=False)


async def _send_main_menu(update, context, edit: bool = True):
    user = update.effective_user
    text = await t(user.id, "welcome", name=user.first_name or "friend")

    rows = [
        [Btn(await t(user.id, "menu_support"), callback_data="menu:support", style=SUCCESS)],
        [
            Btn(await t(user.id, "menu_language"), callback_data="menu:lang", style=SUCCESS),
            Btn(await t(user.id, "menu_help"), callback_data="menu:help", style=SUCCESS),
        ],
        [
            Btn(await t(user.id, "menu_channel"), callback_data="menu:channel", style=SUCCESS),
            Btn(await t(user.id, "menu_group"), callback_data="menu:group", style=SUCCESS),
        ],
    ]
    if is_owner(user.id):
        rows.append([Btn(await t(user.id, "menu_owner"), callback_data="menu:owner", style=DANGER)])

    markup = kb(rows)

    if update.callback_query:
        try:
            await update.callback_query.edit_message_text(text, reply_markup=markup)
        except Exception:
            await update.callback_query.message.reply_text(text, reply_markup=markup)
    else:
        await update.effective_message.reply_text(text, reply_markup=markup)


async def _support_menu(update, context):
    user = update.effective_user
    rows = [
        [Btn(await t(user.id, "raise_ticket"), callback_data="support:raise", style=SUCCESS)],
        [Btn(await t(user.id, "my_tickets"), callback_data="support:mytickets", style=SUCCESS)],
        [Btn(await t(user.id, "back"), callback_data="menu:back", style=DANGER)],
    ]
    await update.callback_query.edit_message_text(
        await t(user.id, "support_title"), reply_markup=kb(rows)
    )


async def _lang_menu(update, context):
    user = update.effective_user
    rows = [
        [
            Btn(await t(user.id, "lang_en"), callback_data="lang:en", style=SUCCESS),
            Btn(await t(user.id, "lang_hi"), callback_data="lang:hi", style=SUCCESS),
        ],
        [Btn(await t(user.id, "back"), callback_data="menu:back", style=DANGER)],
    ]
    await update.callback_query.edit_message_text(
        await t(user.id, "language_title"), reply_markup=kb(rows)
    )
async def _help_view(update, context):
    user = update.effective_user
    text = f"{await t(user.id, 'help_title')}\n\n{await t(user.id, 'help_body')}"
    rows = [[Btn(await t(user.id, "back"), callback_data="menu:back", style=DANGER)]]
    await update.callback_query.edit_message_text(text, reply_markup=kb(rows), parse_mode=ParseMode.HTML)


async def _channel_view(update, context):
    user = update.effective_user
    link = await get_channel_link()
    rows = []
    if link:
        rows.append([Btn(await t(user.id, "channel_open"), url=link, style=SUCCESS)])
    rows.append([Btn(await t(user.id, "back"), callback_data="menu:back", style=DANGER)])
    await update.callback_query.edit_message_text(
        await t(user.id, "channel_title"), reply_markup=kb(rows)
    )


async def _group_view(update, context):
    user = update.effective_user
    link = await get_group_link()
    rows = []
    if link:
        rows.append([Btn(await t(user.id, "group_open"), url=link, style=SUCCESS)])
    rows.append([Btn(await t(user.id, "back"), callback_data="menu:back", style=DANGER)])
    await update.callback_query.edit_message_text(
        await t(user.id, "group_title"), reply_markup=kb(rows)
    )


async def _set_lang(update, context, lang: str):
    user = update.effective_user
    await set_lang(user.id, lang)
    await update.callback_query.answer(await t(user.id, "lang_set"), show_alert=False)
    await _send_main_menu(update, context)


async def cb_dispatch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data or ""
    await query.answer()

    if data == "menu:back":
        await clear_flow(update.effective_user.id)
        await _send_main_menu(update, context)
        return
    if data == "menu:support":
        await _support_menu(update, context)
        return
    if data == "menu:lang":
        await _lang_menu(update, context)
        return
    if data == "menu:help":
        await _help_view(update, context)
        return
    if data == "menu:channel":
        await _channel_view(update, context)
        return
    if data == "menu:group":
        await _group_view(update, context)
        return
    if data == "menu:owner":
        from handlers.owner import open_owner_panel
        await open_owner_panel(update, context)
        return
    if data.startswith("lang:"):
        await _set_lang(update, context, data.split(":", 1)[1])
        return

    if data.startswith("support:"):
        from handlers.tickets import handle_support_cb
        await handle_support_cb(update, context)
    elif data.startswith("type:"):
        from handlers.tickets import handle_type_cb
        await handle_type_cb(update, context)
    elif data.startswith("ticket:"):
        from handlers.tickets import handle_ticket_cb
        await handle_ticket_cb(update, context)
    elif data.startswith("accept:"):
        from handlers.tickets import handle_accept
        await handle_accept(update, context)
    elif data.startswith("reject:"):
        from handlers.tickets import handle_reject
        await handle_reject(update, context)
    elif data.startswith("owner:"):
        from handlers.owner import handle_owner_cb
        await handle_owner_cb(update, context)
    elif data.startswith("captcha:"):
        from handlers.owner import handle_captcha_cb
        await handle_captcha_cb(update, context)


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        return
    await clear_flow(update.effective_user.id)
    await update.message.reply_text(await t(update.effective_user.id, "cancelled"))


def register(app):
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("cancel", cmd_cancel))
    app.add_handler(CallbackQueryHandler(
        cb_dispatch,
        pattern=r"^(menu|lang|support|type|ticket|accept|reject|owner|captcha):",
    ))
