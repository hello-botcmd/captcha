from config import CHANNEL_LINK, GROUP_LINK
from db.mongo import col


async def get_setting(key: str, default=None):
    doc = await col("settings").find_one({"_id": key})
    return doc["value"] if doc else default


async def set_setting(key: str, value) -> None:
    await col("settings").update_one({"_id": key}, {"$set": {"value": value}}, upsert=True)

async def get_captcha_mode() -> str:
    return await get_setting("captcha_mode", "off")


async def set_captcha_mode(mode: str) -> None:
    await set_setting("captcha_mode", mode)


async def get_channel_link() -> str:
    return await get_setting("channel_link", CHANNEL_LINK)


async def get_group_link() -> str:
    return await get_setting("group_link", GROUP_LINK)
