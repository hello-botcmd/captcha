from datetime import datetime, timezone

from db.mongo import col


async def record_relay(chat_id: int, msg_id: int, ticket_id: str, user_id: int, direction: str):
    await col("relays").insert_one({
        "chat_id": chat_id,
        "msg_id": msg_id,
        "ticket_id": ticket_id,
        "user_id": user_id,
        "direction": direction,
        "created_at": datetime.now(timezone.utc),
    })


async def find_relay(chat_id: int, msg_id: int):
    return await col("relays").find_one({"chat_id": chat_id, "msg_id": msg_id})
