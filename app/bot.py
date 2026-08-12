from __future__ import annotations

import asyncio
import threading

import uvicorn
from aiogram import Bot, Dispatcher

from .config import settings
from .database import init_db
from .handlers import router
from .web import app as fastapi_app


def run_health_server():
    uvicorn.run(fastapi_app, host="0.0.0.0", port=8000, log_level="warning")


async def main():
    await init_db()

    threading.Thread(target=run_health_server, daemon=True).start()

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(router)

    print("LexPilot AI is running.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
