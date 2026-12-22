import os
from dotenv import load_dotenv

load_dotenv()

def _int(v, d=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d

BOT_TOKEN = os.environ["BOT_TOKEN"]
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.environ.get("MONGO_DB", "grouphelp_bot")

OWNER_IDS = [int(x) for x in os.environ.get("OWNER_IDS", "").split(",") if x.strip()]

ADMIN_GC_ID = _int(os.environ.get("ADMIN_GC_ID"))
MAIN_GC_ID = _int(os.environ.get("MAIN_GC_ID"))

CHANNEL_LINK = os.environ.get("CHANNEL_LINK", "")
GROUP_LINK = os.environ.get("GROUP_LINK", "")

WEB_BASE_URL = os.environ.get("WEB_BASE_URL", "http://localhost:8080").rstrip("/")
WEB_HOST = os.environ.get("WEB_HOST", "0.0.0.0")
WEB_PORT = _int(os.environ.get("WEB_PORT"), 8080)

CAPTCHA_TIMEOUT = _int(os.environ.get("CAPTCHA_TIMEOUT"), 120)
