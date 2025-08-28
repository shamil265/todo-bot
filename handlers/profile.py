from aiogram import Router, types, F
from aiogram.filters import Command

from services.storage import get_user_profile, check_achievements
from keyboards.main_menu import get_main_menu

router = Router()

#! -------------------------------
#! Команда /profile или кнопка
#! -------------------------------
@router.message(Command('profile'))
@router.message(F.text == '👤 Профиль')
async def cmd_profile(message:types.Message):
    user = get_user_profile(message.from_user.id)

    if not user:
        await message.answer('⚠️ Ты ещё не зарегистрирован. Напиши /start')
        return
    
    user_id ,username, tasks_total, tasks_done = user

    if tasks_total > 0:
        progress = int((tasks_done / tasks_total) * 5)
    else:
        progress = 0
    progress_bar = '🟩' * progress + '⬜' * (5 - progress)

    # Достижения
    achievements = check_achievements(user_id)
    if achievements:
        achievements_text = '\n'.join(achievements)
    else:
        achievements_text = 'Пока нет достижений 🙃'

    text = (
        f"👤 Профиль {username or user_id}\n\n"
        f"📊 Статистика:\n"
        f"Всего добавлено: {tasks_total}\n"
        f"Выполнено: {tasks_done}\n"
        f"Активные: {tasks_total - tasks_done}\n\n"
        f"📈 Прогресс: {progress_bar}\n\n"
        f"🏅 Достижения:\n{achievements_text}"
    )

    await message.answer(text, reply_markup=get_main_menu())