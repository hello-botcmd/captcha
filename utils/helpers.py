from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist() -> datetime:
    return datetime.now(IST)


def fmt_time(dt) -> str:
    if not dt:
        return "\u2014"
    if isinstance(dt, str):
        return dt
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")


def msg_link(chat_id: int, msg_id: int) -> str:
    if chat_id and str(chat_id).startswith("-100"):
        internal = str(chat_id)[4:]
        return f"https://t.me/c/{internal}/{msg_id}"
    return f"tg://privatepost?id={chat_id}&post={msg_id}"


async def reply_ephemeral(update, text: str, reply_markup=None, parse_mode="HTML"):
    """Reply ephemerally \u2014 only the acting user sees it inside the group."""
    query = update.callback_query
    msg = update.effective_message

    if query is not None:
        params = {"callback_query_id": query.id}
        await query.message.reply_text(
            text,
            reply_markup=reply_markup,
            parse_mode=parse_mode,
            api_kwargs={"ephemeral_message_parameters": params},
        )
    else:
        params = {"receiver_user_id": update.effective_user.id}
        await msg.reply_text(
            text,
            reply_markup=reply_markup,
            parse_mode=parse_mode,
            api_kwargs={"ephemeral_message_parameters": params},
        )


async def send_ephemeral(bot, chat_id: int, user_id: int, text: str,
                         reply_markup=None, parse_mode="HTML"):
    params = {"receiver_user_id": user_id}
    return await bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=reply_markup,
        parse_mode=parse_mode,
        api_kwargs={"ephemeral_message_parameters": params},
    )
