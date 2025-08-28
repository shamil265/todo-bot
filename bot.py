import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import config

from handlers.start import router as start_router
from handlers.tasks import router as tasks_router
from handlers.profile import router as profile_router
from services.storage import init_db
async def main():
    # Инициализируем базу (создаст таблицу, если ее нет)
    init_db()

    # Создаем объект бота
    bot = Bot(token=config.TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    
    # Диспетчер управляет всеми обработчиками 
    dp = Dispatcher()
    
    # Подключаем роутеры
    dp.include_router(start_router)
    dp.include_router(tasks_router)
    dp.include_router(profile_router)

    # Запуск бота (long polling)
    print('Бот запущен!')
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())