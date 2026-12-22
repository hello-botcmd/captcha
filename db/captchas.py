import secrets
from datetime import datetime, timezone, timedelta

from db.mongo import col

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist() -> datetime:
    return datetime.now(IST)


async def create_captcha(user_id: int, group_id: int, number: int, mode: str, timeout: int):
    token = secrets.token_urlsafe(16)
    doc = {
        "token": token,
        "user_id": user_id,
        "group_id": group_id,
        "number": str(number),
        "mode": mode,
        "solved": False,
        "ip": None,
        "created_at": now_ist(),
        "expires_at": now_ist() + timedelta(seconds=timeout),
    }
    await col("captchas").insert_one(doc)
    return doc


async def get_captcha_by_token(token: str):
    return await col("captchas").find_one({"token": token})


async def get_pending_captcha(user_id: int, group_id: int):
    return await col("captchas").find_one({
        "user_id": user_id,
        "group_id": group_id,
        "solved": False,
        "expires_at": {"$gt": now_ist()},
    })


async def mark_solved(token: str, ip: str | None = None):
    await col("captchas").update_one(
        {"token": token},
        {"$set": {"solved": True, "ip": ip, "solved_at": now_ist()}},
    )


async def ip_used_by_other(ip: str, user_id: int) -> bool:
    doc = await col("captcha_ips").find_one({"ip": ip, "user_id": {"$ne": user_id}})
    return doc is not None


async def record_ip(ip: str, user_id: int):
    await col("captcha_ips").update_one(
        {"ip": ip},
        {"$set": {"ip": ip, "user_id": user_id},
         "$setOnInsert": {"first_seen": now_ist()}},
        upsert=True,
    )
