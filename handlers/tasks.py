from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile

from services.storage import (
    add_task, increment_task_total, get_tasks, 
    delete_task, clear_tasks, get_user_profile
)
from keyboards.main_menu import get_main_menu, get_sort_inline

router = Router()

# Список всех кнопок меню
MENU_BUTTONS = {
    "➕ Добавить задачу",
    "📋 Список задач",
    "👤 Профиль", 
    "📊 Трекер привычек",
    "🗑 Очистить всё"
}

#! ===============================
#! ОБРАБОТЧИКИ КНОПОК МЕНЮ
#! ===============================

@router.message(F.text == '➕ Добавить задачу')
async def add_task_button(message: types.Message):
    photo = FSInputFile('images/add.png')
    await message.answer_photo(
        photo, 
        caption='✍️ Напиши задачу одним сообщением — я её сохраню.'
    )

@router.message(F.text == '📋 Список задач')
async def show_task_list_button(message: types.Message):
    await show_task_list(message, 'asc')

@router.message(F.text == '🗑 Очистить всё')
async def clear_all(message: types.Message):
    clear_tasks(message.from_user.id)
    photo = FSInputFile('images/clear.png')
    await message.answer_photo(photo, caption='🗑 Все задачи удалены.')

@router.message(F.text == '📊 Трекер привычек')
async def habits_button(message: types.Message):
    await message.answer('🚧 Трекер привычек в разработке!')

#! ===============================
#! ОБРАБОТЧИКИ КОМАНД
#! ===============================

@router.message(Command('add'))
async def cmd_add(message: types.Message):
    task_text = message.text.replace('/add', '').strip()
    if task_text:
        add_task(message.from_user.id, task_text)
        increment_task_total(message.from_user.id)
        photo = FSInputFile('imagees/add.png')
        await message.answer_photo(photo, caption=f'✅ Задача добавлена: {task_text}')
    else:
        await message.answer('⚠️ Нужно написать текст задачи после команды /add')

@router.message(Command('list'))
async def cmd_list_command(message: types.Message):
    await show_task_list(message, 'asc')

#! ===============================
#! ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ
#! ===============================

@router.message(F.text & ~F.text.in_(MENU_BUTTONS) & ~F.text.startswith('/'))
async def add_task_text(message: types.Message):
    add_task(message.from_user.id, message.text)
    increment_task_total(message.from_user.id)
    photo = FSInputFile('images/add.png')
    await message.answer_photo(photo, caption=f'✅ Задача добавлена: {message.text}')

#! ===============================
#! ОБРАБОТЧИКИ INLINE-КНОПОК
#! ===============================

@router.callback_query(F.data.startswith('done:'))
async def handle_done_callback(callback: types.CallbackQuery):
    task_id = int(callback.data.split(':')[1])
    delete_task(task_id, callback.from_user.id)
    
    user = get_user_profile(callback.from_user.id)
    photo = FSInputFile('images/add.png')
    await callback.message.answer_photo(
        photo,
        caption=(
            f"✅ Задача выполнена!\n\n"
            f"📊 Статистика:\n"
            f"Всего добавлено: {user[2]}\n"
            f"Выполнено: {user[3]}\n"
            f"Активные: {user[2] - user[3]}"
        )
    )
    await callback.answer('Задача завершена!')

@router.callback_query(F.data.startswith('sort:'))
async def handle_sort_callback(callback: types.CallbackQuery):
    order = callback.data.split(':')[1]
    tasks = get_tasks(callback.from_user.id, order=order)
    if not tasks:
        await callback.answer('❌ Задач нет.')
        return

    photo = FSInputFile('images/list.png')
    await callback.message.answer_photo(
        photo,
        caption=f'📋 Твои задачи (сортировка {"A→Я" if order=="asc" else "Я→A"}):',
        reply_markup=get_sort_inline(order)
    )

    for task_id, text in tasks:
        kb = InlineKeyboardBuilder()
        kb.button(text='✅ Сделано', callback_data=f'done:{task_id}')
        await callback.message.answer(f'📌 {text}', reply_markup=kb.as_markup())

#! ===============================
#! ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
#! ===============================

async def show_task_list(message: types.Message, order: str):
    tasks = get_tasks(message.from_user.id, order=order)
    if not tasks:
        await message.answer('У тебя пока нет задач.')
        return

    photo = FSInputFile('images/list.png')
    await message.answer_photo(
        photo,
        caption=f'📋 Твои задачи (сортировка {"A→Я" if order=="asc" else "Я→A"}):',
        reply_markup=get_sort_inline(order)
    )

    for task_id, text in tasks:
        kb = InlineKeyboardBuilder()
        kb.button(text='✅ Сделано', callback_data=f'done:{task_id}')
        await message.answer(f'📌 {text}', reply_markup=kb.as_markup())