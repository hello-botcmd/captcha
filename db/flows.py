from datetime import datetime, timezone

from db.mongo import col


async def set_flow(user_id: int, flow: str, data: dict | None = None):
    await col("flows").update_one(
        {"user_id": user_id},
        {"$set": {"user_id": user_id, "flow": flow, "data": data or {},
                  "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


async def get_flow(user_id: int):
    return await col("flows").find_one({"user_id": user_id})


async def clear_flow(user_id: int):
    await col("flows").delete_one({"user_id": user_id})
