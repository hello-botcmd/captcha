import asyncio
import logging

from telegram.ext import Application

from config import BOT_TOKEN
from db.mongo import init_indexes
from handlers import register_all
from web.server import run_web

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("aiohttp.access").setLevel(logging.WARNING)
log = logging.getLogger("bot")


async def main():
    init_indexes()

    application = Application.builder().token(BOT_TOKEN).build()
    register_all(application)

    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)

    web_task = asyncio.create_task(run_web())
    log.info("bot started")

    try:
        await asyncio.Event().wait()
    finally:
        web_task.cancel()
        try:
            await web_task
        except Exception:
            pass
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
