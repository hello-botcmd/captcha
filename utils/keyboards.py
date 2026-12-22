from telegram import InlineKeyboardButton, InlineKeyboardMarkup

SUCCESS = "success"
DANGER = "danger"
PRIMARY = "primary"


def Btn(text: str, callback_data: str | None = None, url: str | None = None,
        style: str | None = None) -> InlineKeyboardButton:
    kwargs = {}
    if callback_data is not None:
        kwargs["callback_data"] = callback_data
    if url is not None:
        kwargs["url"] = url
    if style is not None:
        try:
            return InlineKeyboardButton(text, style=style, **kwargs)
        except TypeError:
            return InlineKeyboardButton(text, **kwargs)
    return InlineKeyboardButton(text, **kwargs)


def kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(rows)
