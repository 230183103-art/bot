from aiogram import Router, F
import asyncio
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from states.BuyKey import BuyKey
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database.db import save_order, check_order, extend_subscription
from keyboards.tariff_buttons import tariff_buttons
import requests

router = Router()
MONECLE_ID = 49853
MONECLE_KEY = "0551a3c0c37b20d2cd67da66bdd9f242b1c59327ddcadf80aa4664790acdb58a"
MONECLE_API = "https://monecle.com/api/"
tariffs_price = {'7': 100, '30': 200, '90': 300, '180': 400, '100000': 500}


@router.message(F.text == '🔑 Купить ключ')
async def buy_cmd(message: Message, state: FSMContext):
    await message.answer('Выберите один из тарифов:', reply_markup=tariff_buttons)
    await state.set_state(BuyKey.waiting_tariff)


@router.callback_query(BuyKey.waiting_tariff)
async def wait_tariff(callback: CallbackQuery, state: FSMContext):
    tariff = callback.data
    price = tariffs_price[tariff]

    # 1. Создание продукта
    product_params = {
        "method": "EditGood",
        "id": MONECLE_ID,
        "key": MONECLE_KEY,
        "title": f"Тариф {tariff}",
        "price": price,
        "currency": "RUB",
        "content": "Спасибо за покупку! Доступ будет в личном кабинете."
    }
    product_resp = requests.post(MONECLE_API, data=product_params).json()
    good_id = product_resp.get("good_id")
    if not good_id:
        await callback.message.answer("❌ Ошибка при создании продукта")
        return

    # 2. Создание заказа
    order_params = {
        "method": "new_order",
        "id": MONECLE_ID,
        "key": MONECLE_KEY,
        "goods[0]": good_id,
        "buyer[email]": "test@test.com",
        "buyer[phone]": "71234567890"
    }
    order_resp = requests.post(MONECLE_API, data=order_params).json()
    print("Создание заказа:", order_resp)

    if order_resp.get("status") != "ok":
        await callback.message.answer(f"❌ Ошибка: {order_resp.get('message')}")
        return

    order_id = order_resp.get("order_id")
    order_hash = order_resp.get("hash")
    telegram_id = callback.from_user.id

    # 3. Ссылка на оплату
    pay_url = f"https://monecle.com/pay?id={order_id}&hash={order_hash}"
    await callback.message.answer(f"✅ Заказ создан!\nОплатите по ссылке:\n{pay_url}")

    # сохраняем заказ
    await save_order(order_id, telegram_id, 'wait')

    # запускаем отдельную задачу для отслеживания статуса
    asyncio.create_task(track_payment(str(order_id), telegram_id, tariff))
    await state.clear()
# handlers/key.py
from loader import bot  # импорт только самого бота, без Dispatcher/routers

async def track_payment(order_id: int, telegram_id: int, tariff):
    for _ in range(360):
        status = await check_order(order_id)
        if status == 'paid':
            await bot.send_message(telegram_id, "✅ Оплата получена!")
            await extend_subscription(telegram_id, tariff, device_info=None)
            break
        await asyncio.sleep(5)
    else:
        await save_order(order_id, telegram_id, 'failed')
        await bot.send_message(telegram_id, "❌ Оплата не поступила в течение 30 минут.")
