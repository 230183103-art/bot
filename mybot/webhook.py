from flask import Flask, request
import json
import asyncio
from database.db import save_order

app = Flask(__name__)
SECRET_KEY = "0551a3c0c37b20d2cd67da66bdd9f242b1c59327ddcadf80aa4664790acdb58a"

@app.route('/monecle_webhook', methods=['POST'])
def monecle_webhook():
    try:
        data = request.form.to_dict()
        print("Webhook received:", data)

        # Проверка секрета
        if data.get('secret') != SECRET_KEY:
            print("❌ Неверный секретный ключ")
            return "Forbidden", 403

        # Проверка типа
        if data.get('type') != 'paid_order':
            print("❌ Не тот тип вебхука")
            return "Ignored", 200

        # Разбор JSON
        order = json.loads(data.get('order', '{}'))
        buyer = json.loads(data.get('buyer', '{}'))

        print("Секрет:", data.get('secret'))
        print("Тип:", data.get('type'))
        print("Заказ:", order)
        print("Покупатель:", buyer)

        order_id = order.get('order_id')
        buyer_name = buyer.get('name')
        status = order.get('status')

        if status != 'Оплачено':
            print(f"Заказ {order_id} ещё не оплачен")
            return "Ignored", 200

        # Сохранение в базу (безопасно)
        try:
            asyncio.run(save_order(order_id, buyer_name, 'paid'))
            print(f"✅ Заказ {order_id} сохранён в базе")
        except Exception as e:
            print("⚠️ Ошибка при сохранении заказа в базе:", e)

        return "ok", 200

    except Exception as e:
        print("❌ Ошибка в обработке вебхука:", e)
        return "Internal Server Error", 500


if __name__ == '__main__':
    app.run(port=5000, debug=True)
