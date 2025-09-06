from aiogram import Router, F
from keyboards.approve_buttons import approve_buttons
import asyncio
from aiogram.fsm.context import FSMContext
from states.Deactivate_key import Deactivate_key
from states.User_information import User_information
from states.Add_key import Add_key
from states.Extend_subscribtion import Extend_subscribtion
from keyboards.main import main_menu
from keyboards.back_keyboard import back_keyboard_admin
from keyboards.admin_buttons import admin_buttons
from database.db import get_user, all_users, show_orders, remove_key_from_user, get_all_keys, add_key, extend_subscription
from aiogram.types import Message, CallbackQuery

router = Router()
@router.message(F.text == 'Назад в меню Администратора')
async def back_keyboard(message:Message):
    await message.answer('Вы вернулись в меню администратора!', reply_markup = admin_buttons)

@router.message(F.text == '👤 Мой профиль')
async def profile_cmd(message: Message):
    user_id = message.from_user.id
    user = await get_user(user_id)
    if user_id == 7078487815:
        await message.answer('Вы хотите открыть окно администратора?', reply_markup = approve_buttons)
    else:
        await message.answer(f"""
👤 Ваш профиль

🆔 ID: {user['telegram_id']}
📛 Имя: {user['name'] if user['name'] else 'не указано'}
📧 Email: {user['email'] if user['email'] else 'не указан'}
📦 Тариф: {user['tariff'] if user['tariff'] else 'нет активного тарифа'}
⏳ Оплачено до: {user['paid_until'] if user['paid_until'] else '—'}
📱 Устройство: {user['device_info'] if user['device_info'] else '—'}
🔑 Ваш ключ: {user['key_id'] if user['key_id'] else '—'}
""", reply_markup=main_menu)

@router.callback_query(F.data == "approve")
async def admin_interface(call: CallbackQuery):
    await call.message.answer(
        "Вы находитесь в Меню Администратора :)\nВыберите действия:",
        reply_markup=admin_buttons
    )

# Хэндлер для всего остального
@router.callback_query(F.data == "deny")
async def user_profile(call: CallbackQuery):
    user_id = call.from_user.id
    user = await get_user(user_id)

    await call.message.answer(f"""
👤 Ваш профиль

🆔 ID: {user['telegram_id']}
📛 Имя: {user['name'] if user['name'] else 'не указано'}
📧 Email: {user['email'] if user['email'] else 'не указан'}
📦 Тариф: {user['tariff'] if user['tariff'] else 'нет активного тарифа'}
⏳ Оплачено до: {user['paid_until'] if user['paid_until'] else '—'}
📱 Устройство: {user['device_info'] if user['device_info'] else '—'}
🔑 Ваш ключ: {user['key_id'] if user['key_id'] else '—'}
""", reply_markup=main_menu)

@router.message(F.text == 'Список всех пользователей')
async def get_all_users_handler(message: Message):
    users = await all_users()  # функция из БД
    if not users:
        await message.answer("Нет зарегистрированных пользователей.")
        return
    
    text = "👥 Список всех пользователей:\n\n"
    for u in users:
        text += (
            f"🆔 ID: {u.get('telegram_id')}\n"
            f"👤 Имя: {u.get('name') or '—'}\n"
            f"📧 Email: {u.get('email') or '—'}\n"
            f"💳 Тариф: {u.get('tariff') or '—'}\n"
            f"⏳ Оплачено до: {u.get('paid_until') or '—'}\n"
            f"📱 Устройство: {u.get('device_info') or '—'}\n"
            f"🔑 Ключ: {u.get('key_id') or '—'}\n"
            "-------------------------\n"
        )
    await message.answer(text, reply_markup = back_keyboard_admin)

    
@router.message(F.text == 'Деактивировать ключ пользователя')
async def deactivate_key_cmd(message: Message, state: FSMContext):
    await message.answer('Введите user_id пользователя, чей ключ вы хотите деактивировать:')
    await state.set_state(Deactivate_key.telegram_id)


@router.message(Deactivate_key.telegram_id)
async def deactivate_key(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Введите корректный user_id (число).", reply_markup = back_keyboard_admin)
        return
    result = await remove_key_from_user(user_id)

    if result:
        await message.answer(f"✅ Ключ пользователя с ID {user_id} успешно деактивирован!", reply_markup = back_keyboard_admin)
    else:
        await message.answer(f"⚠ Пользователь с ID {user_id} не найден или у него нет ключа.", reply_markup = back_keyboard_admin)

    await state.clear()

@router.message(F.text == 'Информация о пользователе')
async def user_information_cmd(message: Message, state: FSMContext):
    await message.answer("Введите user_id пользователя, чью информацию вы хотите узнать:")
    await state.set_state(User_information.telegram_id)


@router.message(User_information.telegram_id)
async def user_information(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
    except ValueError:
        await message.answer("❌ Введите корректный user_id (число).", reply_markup = back_keyboard_admin)
        return

    user = await get_user(user_id)

    if user:
        text = (
            f"👤 Профиль пользователя\n\n"
            f"🆔 ID: {user['telegram_id']}\n"
            f"📛 Имя: {user['name'] or 'не указано'}\n"
            f"📧 Email: {user['email'] or 'не указан'}\n"
            f"📦 Тариф: {user['tariff'] or 'нет активного тарифа'}\n"
            f"⏳ Оплачено до: {user['paid_until'] or '—'}\n"
            f"📱 Устройство: {user['device_info'] or '—'}\n"
            f"🔑 Ключ: {user['key_id'] or '—'}"
        )
        await message.answer(text, reply_markup = back_keyboard_admin)
    else:
        await message.answer(f"⚠ Пользователь с ID {user_id} не найден.", reply_markup = back_keyboard_admin)

    await state.clear()

@router.message(F.text == 'Показать список всех заказов')
async def show_orders_cmd(message: Message):
    orders = await show_orders()
    
    if not orders:
        await message.answer("❌ Нет зарегистрированных заказов.")
        return

    text = "📋 Список заказов:\n\n"
    for order in orders:
        text += f"""
🔑 Заказ: {order.get('order_id', '—')}
👤 Пользователь: {order.get('telegram_id', '—')}
📦 Статус: {order.get('status', '—')}
———————————————
"""

    await message.answer(text, reply_markup=back_keyboard_admin)


    
@router.message(F.text == 'Список всех ключей')
async def get_all_keys_handler(message: Message):
    keys = await get_all_keys()  # функция из БД
    if not keys:
        await message.answer("🔑 Нет зарегистрированных ключей.")
        return

    text = "📋 Список всех ключей\n\n"
    for k in keys:
        text += (
            f"🔑 Ключ: {k.get('key_id')}\n"
            f"💳 Тариф: {k.get('tariff') or '—'}\n"
            f"👤 Выдан пользователю: {k.get('issued_to') or '—'}\n"
            f"📅 Дата выдачи: {k.get('issued_date') or '—'}\n"
            f"⏳ Дата окончания: {k.get('expiry_date') or '—'}\n"
            f"📱 Устройство: {k.get('device_info') or '—'}\n"
            f"⚡ Статус: {'✅ Активен' if k.get('status') == 1 else '❌ Неактивен'}\n"
            "-------------------------\n"
        )

    await message.answer(text, reply_markup=back_keyboard_admin)





@router.message(F.text == 'Добавить ключ')
async def add_key_cmd(message: Message, state: FSMContext):
    await message.answer('Введите ключ, который хотите добавить:')
    await state.set_state(Add_key.key_id)


@router.message(Add_key.key_id)
async def process_add_key(message: Message, state: FSMContext):
    key_id = message.text.strip()

    try:
        # тут вызываем функцию работы с БД, а не сам хендлер
        await add_key(key_id)  
        await message.answer('✅ Ключ успешно сохранён в базе данных!', reply_markup=back_keyboard_admin)
    except Exception as e:
        await message.answer(f'❌ Ошибка при сохранении ключа: {e}', reply_markup=back_keyboard_admin)

    await state.clear()




@router.message(F.text == 'Продлить подписку')
async def extend_subscribtion_telegram_id(message: Message, state: FSMContext):
    await message.answer('Введите user_id пользователя, которому вы хотите продлить подписку:')
    await state.set_state(Extend_subscribtion.telegram_id)


@router.message(Extend_subscribtion.telegram_id)
async def extend_subscribtion_days(message: Message, state: FSMContext):
    await state.update_data(user_id=message.text)  # сохраняем user_id
    await message.answer('На сколько дней продлеваем подписку?')
    await state.set_state(Extend_subscribtion.days)


@router.message(Extend_subscribtion.days)
async def extend_subscribtion_cmd(message: Message, state: FSMContext):
    data = await state.get_data()
    user_id = int(data['user_id'])  # достаем сохранённый user_id
    days = int(message.text)        # количество дней

    await extend_subscription(user_id, days, None)  # твоя функция обновления
    await message.answer('✅ Подписка пользователя продлена!', reply_markup=back_keyboard_admin)
    await state.clear()

    
    
