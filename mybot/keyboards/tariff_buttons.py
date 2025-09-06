from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


tariff_buttons = InlineKeyboardMarkup(
    inline_keyboard = [
        [InlineKeyboardButton(text='Тариф 1', callback_data = '7')],
        [InlineKeyboardButton(text='Тариф 2', callback_data = '30')],
        [InlineKeyboardButton(text='Тариф 3', callback_data = '90')],
        [InlineKeyboardButton(text='Тариф 4', callback_data = '180')],
        [InlineKeyboardButton(text='Тариф 5', callback_data = '100000')]])
