import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

import config
from database import init_db
from handlers import user, admin

async def main():
    logging.basicConfig(level=logging.INFO)
    
    if not config.BOT_TOKEN or config.BOT_TOKEN == "your_bot_token_here":
        logging.error("BOT_TOKEN is missing or not set in .env")
        print("Пожалуйста, добавьте BOT_TOKEN в файл .env")
        return
        
    # Init DB
    await init_db()
    
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    dp.include_routers(user.router, admin.router)
    
    logging.info("Starting bot...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
