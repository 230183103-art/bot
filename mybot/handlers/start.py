from aiogram.types import Message
from database.db import add_user, get_user
from aiogram.filters import Command
from keyboards.main import main_menu
from aiogram.fsm.context import FSMContext
from states.Registration import Registration
from aiogram import Router
import asyncio

router = Router()

@router.message(Command('start'))
async def start_cmd(message:Message, state:FSMContext):
    user = await get_user(message.from_user.id)
    if user:
        await message.answer('✨ Добро пожаловать в наш сервис!  \nЗдесь вы можете:  \n🔑 Купить ключ и получить доступ к рассыльщику  \n👤 Управлять своим профилем  \n❓ Найти ответы на частые вопросы или связаться с поддержкой  \nВыберите нужный пункт в меню ниже ⬇️', reply_markup = main_menu)
    else:
        await message.answer("✨ Добро пожаловать!\n\n"
    "🔑 Вы попали в наш сервис по покупке ключей.\n\n"
    "Чтобы продолжить и получить полный доступ ко всем возможностям, "
    "необходимо пройти небольшую регистрацию.\n"
    "Это займёт всего пару минут ⏳\n\n"
    "📝 Пожалуйста, введите своё имя:")        
        await state.set_state(Registration.name)

@router.message(Registration.name)
async def waiting_name(message:Message, state:FSMContext):
    await state.update_data(name = message.text)
    await message.answer('Введите свои email:')
    await state.set_state(Registration.email)

@router.message(Registration.email)
async def waiting_email(message:Message, state:FSMContext):
    data = await state.get_data()
    user_name = data.get('name')
    email = message.text
    user_id = message.from_user.id
    await message.answer('Регистрация завершена.\nБлагодарим вас за терпение!', reply_markup = main_menu)
    await add_user(user_id, user_name, email)
    await state.clear()
    
    
