from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from handlers.profile import router as profile_router
from handlers.start import router as start_router
from handlers.key import router as key_router
from handlers.help import router as help_router
from database.db import create_tables, drop_tables
from loader import bot
import asyncio


dp = Dispatcher(storage=MemoryStorage())

# Подключаем роутеры
dp.include_router(start_router)
dp.include_router(help_router)
dp.include_router(profile_router)
dp.include_router(key_router)


# === Основной запуск ===
async def main():
    await drop_tables()
    await create_tables()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
