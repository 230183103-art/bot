from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

back_keyboard = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text = 'Назад')]
        ], resize_keyboard = True)

back_keyboard_admin = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text = 'Назад в меню Администратора')]
        ], resize_keyboard = True)
