from aiogram import Router, types
from aiogram.filters import Command

from services.storage import add_user
from keyboards.main_menu import get_main_menu

# Router - это модуль aiogram, который объединяет обработчики команд
router = Router()

#! -------------------------------
#! Обработчик команды /start
#! -------------------------------
@router.message(Command('start'))
async def cmd_start(message: types.Message):
    # сохраняем пользователя в базе (если нет - создастся)
    add_user(
        message.from_user.id,
        message.from_user.username or message.from_user.full_name
    )


    await message.answer(
        '👋 Привет! Я твой To-Do бот.\n'
        'Здесь ты можешь вести список задач, получать достижения и отслеживать привычки.\n\n'
        'Выбирай действие с помощью кнопок ниже 👇 ',
        reply_markup=get_main_menu() 
    )
