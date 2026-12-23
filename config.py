# language: Python, file: config.py, target: python 3.11+, termux / heroku / vps
import os

from dotenv import load_dotenv

load_dotenv()


def _int(v, d=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d


# --- bot ---
BOT_TOKEN = os.environ.get(
    "BOT_TOKEN",
    "9137694764:AAG7VISV9eRzJxWP8YlRv1E8FN_gnT2-dH8",
)

# --- database ---
MONGO_URI = os.environ.get(
    "MONGO_URI",
    "mongodb+srv://nexacoders2_db_user:dxYh7QOdHvH6OVdd@cluster0.f4qxcbk.mongodb.net/grouphelp_bot?retryWrites=true&w=majority",
)
MONGO_DB = os.environ.get("MONGO_DB", "grouphelp_bot")

# --- owners / admins ---
OWNER_IDS = [
    int(x)
    for x in os.environ.get("OWNER_IDS", "8760574602").split(",")
    if x.strip()
]

# --- groups ---
ADMIN_GC_ID = _int(os.environ.get("ADMIN_GC_ID"), -1005752199607)
MAIN_GC_ID = _int(os.environ.get("MAIN_GC_ID"), -1003956889001)

# --- links ---
CHANNEL_LINK = os.environ.get("CHANNEL_LINK", "https://t.me/vlrnetwork")
GROUP_LINK = os.environ.get("GROUP_LINK", "https://t.me/nftvaultz")

# --- web server (captcha page) ---
# Heroku injects PORT; prefer it, fall back to WEB_PORT, then 8080.
WEB_BASE_URL = os.environ.get(
    "WEB_BASE_URL",
    "https://captchaa-737bce1d276a.herokuapp.com",
).rstrip("/")
WEB_HOST = os.environ.get("WEB_HOST", "0.0.0.0")
WEB_PORT = _int(os.environ.get("PORT") or os.environ.get("WEB_PORT"), 8080)

# --- captcha ---
CAPTCHA_TIMEOUT = _int(os.environ.get("CAPTCHA_TIMEOUT"), 120)
