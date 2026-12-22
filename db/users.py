from db.mongo import col


async def get_lang(user_id: int) -> str:
    doc = await col("users").find_one({"user_id": user_id})
    return doc.get("lang", "en") if doc else "en"


async def set_lang(user_id: int, lang: str) -> None:
    await col("users").update_one(
        {"user_id": user_id},
        {"$set": {"lang": lang}},
        upsert=True,
    )
