from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text='➕ Добавить задачу')],
        [KeyboardButton(text='📋 Список задач')],
        [KeyboardButton(text='👤 Профиль')],
        [KeyboardButton(text='📊 Трекер привычек')],
        [KeyboardButton(text='🗑 Очистить всё')]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard, 
        resize_keyboard=True,
        one_time_keyboard=False,
        input_field_placeholder='Выбери действие...'
    )

def get_sort_inline(current: str = 'asc') -> InlineKeyboardMarkup:
    asc_label = "▲ A→Я"
    desc_label = "▼ Я→A"

    if current == 'asc':
        asc_label = f"✅ {asc_label}"
    else:
        desc_label = f"✅ {desc_label}"

    markup = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=asc_label, callback_data='sort:asc'),
            InlineKeyboardButton(text=desc_label, callback_data='sort:desc'),
        ]
    ])
    return markup