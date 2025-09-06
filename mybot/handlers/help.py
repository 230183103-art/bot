from aiogram.filters import Command
from database.db import get_user
from aiogram.types import Message
from aiogram import Router, F
import asyncio
from keyboards.back_keyboard import back_keyboard
from keyboards.help_buttons import help_buttons
from keyboards.main import main_menu


router = Router()

@router.message(F.text =='❓ Помощь')
async def help_cmd(message:Message):
    return message.answer('Привет! 👋 Я бот, который помогает покупать ключи для сервиса \n Вот что ты можешь сделать:\n ⃣    Купить ключ 🔑 — выбрать тариф и оформить подписку.\n ⃣    Мой профиль 👤 — посмотреть информацию о вашей подписке и тарифе.\n ⃣    Помощь ❓ — просмотреть эту инструкцию.',reply_markup = help_buttons)
@router.message(F.text =='Назад')
async def back(message:Message):
    await message.answer('Вы вернулись в раздел Помощь:)',reply_markup = help_buttons)

@router.message(F.text =='Детали покупки')
async def details(message:Message):
    await message.answer('Детали покупки\nНажми Купить ключ 🔑.\nЕсли ты новый пользователь — сначала введи email для регистрации.\nВыбери тариф (1 неделя, 1 месяц, 3 месяца, 6 месяцев, навсегда).\nПодтверди данные.\nОплата пока не обязательна (заглушка).', reply_markup=back_keyboard)

@router.message(F.text =='FAQ / Частые вопросы')
async def faq(message:Message):
    await message.answer('FAQ / Частые вопросы\n❓ Что если я не оплатил вовремя?\nПодписка не активируется до оплаты.\n❓ Можно ли сменить тариф?\nТолько после окончания текущего тарифа.', reply_markup=back_keyboard)
    

@router.message(F.text =='Контакты')
async def contacts(message:Message):
    await message.answer('Контакты\nЕсли возникли вопросы:\n📩 support@example.com', reply_markup = back_keyboard)
@router.message(F.text =='Назад в меню')
async def back_to_menu(message:Message):
    await message.answer('Вы вернулись в главное меню :)', reply_markup=main_menu) 


