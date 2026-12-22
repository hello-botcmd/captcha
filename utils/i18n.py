from db.users import get_lang
from locales import en, hi

LOCALES = {"en": en.STRINGS, "hi": hi.STRINGS}
async def t(user_id: int, key: str, **kwargs) -> str:
    lang = await get_lang(user_id)
    strings = LOCALES.get(lang, LOCALES["en"])
    text = strings.get(key, LOCALES["en"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text


def t_lang(lang: str, key: str, **kwargs) -> str:
    strings = LOCALES.get(lang, LOCALES["en"])
    text = strings.get(key, LOCALES["en"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text
