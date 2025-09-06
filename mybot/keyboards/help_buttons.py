from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

help_buttons = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text = 'Детали покупки')],
        [KeyboardButton(text = 'FAQ / Частые вопросы')],
        [KeyboardButton(text = 'Контакты')],
        [KeyboardButton(text = 'Назад в меню')]
        ], resize_keyboard = True)
