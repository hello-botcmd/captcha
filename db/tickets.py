import secrets
from datetime import datetime, timezone, timedelta

from db.mongo import col

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist() -> datetime:
    return datetime.now(IST)


def gen_ticket_id() -> str:
    return f"T-{secrets.token_hex(3).upper()}"


async def create_ticket(user_id, username, first_name, issue_type, description):
    doc = {
        "ticket_id": gen_ticket_id(),
        "user_id": user_id,
        "username": username,
        "first_name": first_name,
        "issue_type": issue_type,
        "description": description,
        "status": "pending",
        "created_at": now_ist(),
        "opened_at": None,
        "solved_at": None,
        "admin_id": None,
        "admin_msg_chat_id": None,
        "admin_msg_id": None,
    }
    await col("tickets").insert_one(doc)
    return doc


async def get_ticket(ticket_id):
    return await col("tickets").find_one({"ticket_id": ticket_id})


async def get_ticket_by_admin_msg(chat_id, msg_id):
    return await col("tickets").find_one({
        "admin_msg_chat_id": chat_id,
        "admin_msg_id": msg_id,
    })


async def get_active_ticket_for_user(user_id):
    return await col("tickets").find_one({
        "user_id": user_id,
        "status": {"$in": ["pending", "open"]},
    })


async def list_user_tickets(user_id):
    return [d async for d in col("tickets").find({"user_id": user_id}).sort("created_at", -1)]


async def list_pending_tickets():
    return [d async for d in col("tickets").find({"status": "pending"}).sort("created_at", -1)]


async def update_status(ticket_id, status, admin_id=None):
    update = {"status": status}
    if admin_id is not None:
        update["admin_id"] = admin_id
    if status == "open":
        update["opened_at"] = now_ist()
    if status == "solved":
        update["solved_at"] = now_ist()
    await col("tickets").update_one({"ticket_id": ticket_id}, {"$set": update})


async def attach_admin_msg(ticket_id, chat_id, msg_id):
    await col("tickets").update_one(
        {"ticket_id": ticket_id},
        {"$set": {"admin_msg_chat_id": chat_id, "admin_msg_id": msg_id}},
    )


async def stats():
    today_start = now_ist().replace(hour=0, minute=0, second=0, microsecond=0)
    total = await col("tickets").count_documents({})
    today = await col("tickets").count_documents({"created_at": {"$gte": today_start}})
    pending = await col("tickets").count_documents({"status": "pending"})
    open_ = await col("tickets").count_documents({"status": "open"})
    solved = await col("tickets").count_documents({"status": "solved"})
    rejected = await col("tickets").count_documents({"status": "rejected"})
    return {
        "total": total, "today": today,
        "pending": pending, "open": open_,
        "solved": solved, "rejected": rejected,
    }
