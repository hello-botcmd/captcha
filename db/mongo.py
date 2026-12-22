from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGO_URI, MONGO_DB

_client: AsyncIOMotorClient | None = None
_db = None


def get_db():
    global _client, _db
    if _db is None:
        _client = AsyncIOMotorClient(MONGO_URI)
        _db = _client[MONGO_DB]
    return _db


def col(name: str):
    return get_db()[name]


def init_indexes() -> None:
    db = get_db()
    db.tickets.create_index("ticket_id", unique=True)
    db.tickets.create_index([("user_id", 1), ("created_at", -1)])
    db.tickets.create_index([("status", 1), ("created_at", -1)])
    db.tickets.create_index([("admin_msg_chat_id", 1), ("admin_msg_id", 1)])

    db.admins.create_index("user_id", unique=True)
    db.users.create_index("user_id", unique=True)

    db.captchas.create_index("token", unique=True)
    db.captchas.create_index("expires_at", expireAfterSeconds=0)
    db.captcha_ips.create_index("ip", unique=True)

    db.flows.create_index("user_id", unique=True)
    db.flows.create_index("updated_at", expireAfterSeconds=3600)

    db.relays.create_index([("chat_id", 1), ("msg_id", 1)])
