
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, MessageHandler, filters

from config import OWNER_IDS
from db.admins import add_admin, is_owner, list_admins, remove_admin
from db.flows import clear_flow, get_flow, set_flow
from db.settings import get_captcha_mode, set_captcha_mode
from utils.i18n import t
from utils.keyboards import Btn, DANGER, SUCCESS, kb


async def open_owner_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_owner(user.id):
        await update.callback_query.answer(
            await t(user.id, "owner_only"),
            show_alert=True
        )
        return

    rows = [
        [Btn(await t(user.id, "owner_manage_admins"),
             callback_data="owner:admins", style=SUCCESS)],
        [Btn(await t(user.id, "owner_captcha"),
             callback_data="owner:captcha", style=SUCCESS)],
        [Btn(await t(user.id, "back"),
             callback_data="menu:back", style=DANGER)],
    ]

    await update.callback_query.edit_message_text(
        await t(user.id, "owner_title"),
        reply_markup=kb(rows)
    )


async def _admins_menu(update, context):
    user = update.effective_user

    rows = [
        [Btn(await t(user.id, "owner_add_admin"),
             callback_data="owner:add", style=SUCCESS)],
        [Btn(await t(user.id, "owner_remove_admin"),
             callback_data="owner:remove", style=DANGER)],
        [Btn(await t(user.id, "owner_list_admins"),
             callback_data="owner:list", style=SUCCESS)],
        [Btn(await t(user.id, "back"),
             callback_data="menu:owner", style=DANGER)],
    ]

    await update.callback_query.edit_message_text(
        await t(user.id, "owner_manage_admins"),
        reply_markup=kb(rows)
    )


async def _captcha_menu(update, context):
    user = update.effective_user
    mode = await get_captcha_mode()

    mode_label = await t(
        user.id,
        {
            "off": "mode_off",
            "number": "mode_number",
            "number_ip": "mode_number_ip",
        }.get(mode, "mode_off")
    )

    title = await t(user.id, "captcha_title", mode=mode_label)

    rows = [
        [
            Btn(
                ("\u2713 " if mode == "off" else "")
                + await t(user.id, "captcha_off"),
                callback_data="captcha:off",
                style=DANGER
            )
        ],
        [
            Btn(
                ("\u2713 " if mode == "number" else "")
                + await t(user.id, "captcha_number"),
                callback_data="captcha:number",
                style=SUCCESS
            )
        ],
        [
            Btn(
                ("\u2713 " if mode == "number_ip" else "")
                + await t(user.id, "captcha_number_ip"),
                callback_data="captcha:number_ip",
                style=SUCCESS
            )
        ],
        [
            Btn(
                await t(user.id, "back"),
                callback_data="menu:owner",
                style=DANGER
            )
        ],
    ]

    await update.callback_query.edit_message_text(
        title,
        reply_markup=kb(rows)
    )


async def handle_owner_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user
    data = query.data

    if not is_owner(user.id):
        await query.answer(
            await t(user.id, "owner_only"),
            show_alert=True
        )
        return

    if data == "owner:admins":
        await _admins_menu(update, context)
        return

    if data == "owner:captcha":
        await _captcha_menu(update, context)
        return

    if data == "owner:add":
        await set_flow(user.id, "add_admin")

        await query.edit_message_text(
            await t(user.id, "owner_add_admin_prompt"),
            reply_markup=kb([
                [
                    Btn(
                        await t(user.id, "back"),
                        callback_data="owner:admins",
                        style=DANGER
                    )
                ]
            ])
        )
        return

    if data == "owner:remove":
        await set_flow(user.id, "remove_admin")

        await query.edit_message_text(
            await t(user.id, "owner_remove_admin_prompt"),
            reply_markup=kb([
                [
                    Btn(
                        await t(user.id, "back"),
                        callback_data="owner:admins",
                        style=DANGER
                    )
                ]
            ])
        )
        return

    if data == "owner:list":
        admins = await list_admins()

        owners_txt = "\n".join(
            f"\u2022 <code>{o}</code>" for o in OWNER_IDS
        ) or "\u2014"

        admins_txt = "\n".join(
            f"\u2022 <code>{a}</code>" for a in admins
        ) or "\u2014"

        body = await t(
            user.id,
            "adminlist_body",
            owners=owners_txt,
            admins=admins_txt
        )

        await query.edit_message_text(
            f"<b>{await t(user.id, 'adminlist_title')}</b>\n\n{body}",
            reply_markup=kb([
                [
                    Btn(
                        await t(user.id, "back"),
                        callback_data="owner:admins",
                        style=DANGER
                    )
                ]
            ]),
            parse_mode=ParseMode.HTML
        )
        return


async def handle_captcha_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user

    if not is_owner(user.id):
        await query.answer(
            await t(user.id, "owner_only"),
            show_alert=True
        )
        return

    mode = query.data.split(":", 1)[1]

    await set_captcha_mode(mode)

    await query.answer(
        await t(user.id, "captcha_set", mode=mode)
    )

    await _captcha_menu(update, context)


async def owner_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if update.effective_chat.type != "private":
        return

    if not is_owner(user.id):
        return

    flow = await get_flow(user.id)

    if not flow:
        return

    if flow["flow"] in ("add_admin", "remove_admin"):
        text = update.message.text.strip()

        try:
            uid = int(text)
        except ValueError:
            await update.message.reply_text(
                await t(user.id, "invalid_id")
            )
            return

        if flow["flow"] == "add_admin":
            await add_admin(uid)

            await update.message.reply_text(
                await t(user.id, "owner_admin_added", uid=uid)
            )
        else:
            await remove_admin(uid)

            await update.message.reply_text(
                await t(user.id, "owner_admin_removed", uid=uid)
            )

        await clear_flow(user.id)


def register(app):
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            owner_text_handler
        )
    )
