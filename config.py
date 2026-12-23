import os
from dotenv import load_dotenv

load_dotenv()

def _int(v, d=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d

BOT_TOKEN = os.environ["9137694764:AAG7VISV9eRzJxWP8YlRv1E8FN_gnT2-dH8"]
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://nexacoders2_db_user:dxYh7QOdHvH6OVdd@cluster0.f4qxcbk.mongodb.net/?appName=Cluster0")
MONGO_DB = os.environ.get("MONGO_DB", "grouphelp_bot")

OWNER_IDS = [int(x) for x in os.environ.get("OWNER_IDS", "8760574602").split(",") if x.strip()]

ADMIN_GC_ID = _int(os.environ.get("-1005752199607"))
MAIN_GC_ID = _int(os.environ.get("-1003956889001"))

CHANNEL_LINK = os.environ.get("CHANNEL_LINK", "https://t.me/nftvaultz")
GROUP_LINK = os.environ.get("GROUP_LINK", "https://t.me/vlrnetwork")

WEB_BASE_URL = os.environ.get("WEB_BASE_URL", "https://captchaa-737bce1d276a.herokuapp.com/").rstrip("/")
WEB_HOST = os.environ.get("WEB_HOST", "0.0.0.0")
WEB_PORT = _int(os.environ.get("WEB_PORT"), 8080)

CAPTCHA_TIMEOUT = _int(os.environ.get("CAPTCHA_TIMEOUT"), 120)
