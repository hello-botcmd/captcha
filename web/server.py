import asyncio
import logging

from aiohttp import web

from config import WEB_HOST, WEB_PORT
from db.captchas import (
    get_captcha_by_token,
    ip_used_by_other,
    mark_solved,
    record_ip,
)
from utils.captcha_gen import image_data_url

log = logging.getLogger("web")


def _page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{{font-family:system-ui,-apple-system,sans-serif;background:#f4f6f8;color:#111;margin:0;padding:24px;}}
.card{{max-width:420px;margin:0 auto;background:#fff;border-radius:14px;padding:24px;box-shadow:0 2px 14px rgba(0,0,0,.08);}}
h1{{font-size:1.3rem;margin:0 0 12px;}}
img{{display:block;margin:12px auto;border-radius:8px;}}
input{{font-size:1.2rem;width:100%;padding:12px;border:1px solid #ccc;border-radius:8px;box-sizing:border-box;}}
button{{margin-top:12px;width:100%;font-size:1rem;padding:12px;border:0;border-radius:8px;background:#2563eb;color:#fff;cursor:pointer;}}
.ok{{color:#15803d;}} .err{{color:#b91c1c;}}
small{{color:#666;}}
</style></head><body><div class="card">{body}</div></body></html>"""


async def handle_get(request: web.Request) -> web.Response:
    token = request.match_info["token"]
    doc = await get_captcha_by_token(token)
    if not doc or doc.get("solved"):
        return web.Response(
            text=_page("Invalid", "<h1 class='err'>Invalid or expired captcha</h1>"),
            content_type="text/html", status=400,
        )
    img_url = image_data_url(doc["number"])
    body = f"""
    <h1>\U0001F510 Solve the captcha</h1>
    <p>Enter the number you see below.</p>
    <img src="{img_url}" alt="captcha" width="220" height="90">
    <form method="POST" action="/captcha/{token}">
      <input name="answer" inputmode="numeric" autocomplete="off" required placeholder="Enter number">
      <button type="submit">Verify</button>
    </form>
    <p><small>After verifying, return to Telegram.</small></p>
    """
    return web.Response(text=_page("Captcha", body), content_type="text/html")


async def handle_post(request: web.Request) -> web.Response:
    token = request.match_info["token"]
    doc = await get_captcha_by_token(token)
    if not doc or doc.get("solved"):
        return web.Response(
            text=_page("Invalid", "<h1 class='err'>Invalid or expired captcha</h1>"),
            content_type="text/html", status=400,
        )
    data = await request.post()
    answer = (data.get("answer") or "").strip()
    if answer != str(doc["number"]):
        body = f"""
        <h1 class='err'>Wrong code</h1>
        <p><a href='/captcha/{token}'>Try again</a></p>
        """
        return web.Response(text=_page("Wrong", body), content_type="text/html", status=400)

    ip = request.headers.get("X-Forwarded-For", request.remote or "").split(",")[0].strip()

    if doc.get("mode") == "number_ip" and ip:
        if await ip_used_by_other(ip, doc["user_id"]):
            body = """
            <h1 class='err'>This IP is already used by another account.</h1>
            <p>The bot will remove you from the group.</p>
            """
            return web.Response(text=_page("Denied", body), content_type="text/html", status=403)
        await record_ip(ip, doc["user_id"])

    await mark_solved(token, ip=ip)
    body = """
    <h1 class='ok'>\u2705 Verified</h1>
    <p>You can return to Telegram now.</p>
    """
    return web.Response(text=_page("Verified", body), content_type="text/html")


async def run_web():
    app = web.Application()
    app.router.add_get("/captcha/{token}", handle_get)
    app.router.add_post("/captcha/{token}", handle_post)
    app.router.add_get("/", lambda r: web.Response(text="bot is running", content_type="text/plain"))

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, WEB_HOST, WEB_PORT)
    await site.start()
    log.info("web server on %s:%s", WEB_HOST, WEB_PORT)
    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await runner.cleanup()
