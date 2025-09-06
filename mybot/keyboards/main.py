from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_menu = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text = '👤 Мой профиль')],
        [KeyboardButton(text = '🔑 Купить ключ')],
        [KeyboardButton(text = '❓ Помощь')]], resize_keyboard = True)
