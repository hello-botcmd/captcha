from datetime import datetime, timezone

from config import OWNER_IDS
from db.mongo import col


def is_owner(user_id: int) -> bool:
    return user_id in OWNER_IDS


async def add_admin(user_id: int):
    await col("admins").update_one(
        {"user_id": user_id},
        {"$set": {"user_id": user_id}, "$setOnInsert": {"added_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


async def remove_admin(user_id: int):
    await col("admins").delete_one({"user_id": user_id})


async def is_admin(user_id: int) -> bool:
    if is_owner(user_id):
        return True
    doc = await col("admins").find_one({"user_id": user_id})
    return doc is not None


async def list_admins() -> list[int]:
    return [d["user_id"] async for d in col("admins").find({})]
