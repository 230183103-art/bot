from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

admin_buttons = ReplyKeyboardMarkup(
    keyboard =[
    [KeyboardButton(text = 'Список всех пользователей')],
    [KeyboardButton(text = 'Деактивировать ключ пользователя')],
    [KeyboardButton(text = 'Информация о пользователе')],
    [KeyboardButton(text = 'Продлить подписку')],
    [KeyboardButton(text = 'Добавить ключ')],
    [KeyboardButton(text = 'Список всех ключей')],
    [KeyboardButton(text = 'Показать список всех заказов')],
    [KeyboardButton(text = 'Назад в меню')]], resize_keyboard = True)


