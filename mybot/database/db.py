
import aiosqlite
from datetime import datetime, timedelta
import logging


DB_PATH = 'database/data.db'
async def create_connection():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db
async def create_tables():
    db = await create_connection()
    
    await db.execute("""
        CREATE TABLE IF NOT EXISTS users(
            telegram_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            tariff TEXT,
            paid_until DATE,
            device_info TEXT,
            key_id TEXT UNIQUE
        )
    """)

    await db.execute("""
        CREATE TABLE IF NOT EXISTS keys(
            key_id TEXT PRIMARY KEY,
            tariff TEXT,
            issued_to INTEGER,
            issued_date DATE,
            expiry_date DATE,
            device_info TEXT,
            status INTEGER DEFAULT 0
        )
    """)
    await db.execute("""
         CREATE TABLE IF NOT EXISTS orders(
             order_id INT PRIMARY KEY,
             telegram_id TEXT,
             status TEXT,
             updated_at DATE
         )
        """)

    await db.commit()
    await db.close()


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


# ========== User functions ==========
async def add_user(telegram_id, name, email):
        db = await create_connection()
        await db.execute("INSERT OR IGNORE INTO users (telegram_id, name, email) VALUES (?, ?, ?)",(telegram_id, name, email))
        await db.commit()
        logging.info(f"Добавлен пользователь {telegram_id} ({name}, {email})")


async def update_user(telegram_id, **kwargs):
        db = await create_connection()
        allowed_fields = {"name", "email", "key_id", "tariff", "device_info", "paid_until"}
        updated = []
        for key, value in kwargs.items():
            if key not in allowed_fields:
                logging.warning(f"Игнорируется попытка обновить недопустимое поле '{key}' у {telegram_id}")
                continue
            await db.execute(
                f"UPDATE users SET {key} = ? WHERE telegram_id = ?",(value, telegram_id))
            updated.append(key)
        await db.commit()
        if updated:
            logging.info(f"Пользователь {telegram_id} обновлён: {', '.join(updated)}")
        else:
            logging.warning(f"Пользователь {telegram_id} не был обновлён — нет допустимых полей")


async def get_user(telegram_id):
        db = await create_connection()
        cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?",(telegram_id,))
        row = await cursor.fetchone()
        if not row:
            logging.warning(f"Пользователь {telegram_id} не найден")
            return None
        logging.info(f"Пользователь {telegram_id} получен")
        return dict(row)


async def assign_key(telegram_id, key_id, tariff, device_info):
        db = await create_connection()
        issued_date = datetime.now().strftime('%Y-%m-%d')
        expiry_date = (datetime.now() + timedelta(days=int(tariff))).strftime('%Y-%m-%d')

        await db.execute(
            "UPDATE users SET key_id = ?, tariff = ?, device_info = ?, paid_until = ? WHERE telegram_id = ?",(key_id, tariff, device_info, expiry_date, telegram_id))
        await db.execute('UPDATE keys SET tariff = ?, device_info = ?, issued_to = ?, issued_date = ?, expiry_date = ?, status = 1 WHERE key_id = ?',(tariff, device_info, telegram_id, issued_date, expiry_date, key_id))
        await db.commit()
        logging.info(f"Ключ {key_id} назначен пользователю {telegram_id}, тариф: {tariff}")


async def remove_key_from_user(telegram_id):
        db = await create_connection()
        cursor = await db.execute('SELECT key_id FROM users WHERE telegram_id = ?',(telegram_id,))
        row = await cursor.fetchone()
        if not row or not row[0]:
            logging.warning(f"Попытка удалить ключ у {telegram_id}, но ключ не найден")
            return False

        key_id = row[0]
        await db.execute('UPDATE users SET paid_until = NULL, key_id = NULL, tariff = NULL, device_info=NULL WHERE telegram_id = ?',(telegram_id,))
        await db.execute('UPDATE keys SET status = 0, tariff = NULL, device_info = NULL, issued_to = NULL, issued_date = NULL, expiry_date= NULL WHERE key_id = ?',(key_id,))
        await db.commit()
        logging.info(f"Ключ {key_id} отвязан от пользователя {telegram_id}")
        return True

async def get_user_keys(telegram_id):
        db = await create_connection()
        cursor = await db.execute('SELECT key_id FROM users WHERE telegram_id = ?', (telegram_id,))
        rows = await cursor.fetchall()
        return rows

async def save_order(order_id, telegram_id, status):
    db = await create_connection()
    updated_at = datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
    await db.execute('INSERT OR REPLACE INTO orders (order_id,telegram_id,status, updated_at) VALUES (?,?,?,?)', (order_id,telegram_id,status, updated_at))
    await db.commit()

async def check_order(order_id):
    db = await create_connection()
    cursor = await db.execute(
        "SELECT status FROM orders WHERE order_id = ?", 
        (order_id,)
    )
    row = await cursor.fetchone()
    await cursor.close()
    await db.close()

    if row:
        return row[0]  
    return None


# ========== Admin functions ==========
async def all_users():
        db = await create_connection()
        cursor = await db.execute('SELECT * FROM users')
        rows = await cursor.fetchall()
        logging.info(f"Получен список всех пользователей ({len(rows)} записей)")
        return [dict(row) for row in rows]


async def get_users_by_tariff(tariff):
        db = await create_connection()
        cursor = await db.execute('SELECT * FROM users WHERE tariff = ?',(tariff,))
        rows = await cursor.fetchall()
        logging.info(f"Найдено {len(rows)} пользователей с тарифом {tariff}")
        return [dict(row) for row in rows]

async def get_keys_by_status(status):
        db = await create_connection()
        cursor = await db.execute('SELECT key_id FROM keys WHERE status = ?', (status,))
        rows = await cursor.fetchall()
        return rows
    
async def extend_subscription(telegram_id, days, device_info=None):
        db = await create_connection()
        cursor = await db.execute('SELECT key_id, paid_until FROM users WHERE telegram_id = ?',(telegram_id,))
        row = await cursor.fetchone()

        # Если у пользователя нет ключа
        if not row or not row[0]:
            nonactive_keys = await get_keys_by_status(0)  # 0 = free
            if not nonactive_keys:
                logging.warning(f"Нет свободных ключей для пользователя {telegram_id}")
                return False
            key_id = nonactive_keys[0][0]
            await assign_key(telegram_id=telegram_id, key_id=key_id, tariff=days, device_info=device_info)
            return True

        # Если ключ есть → просто продлеваем
        key_id, paid_until = row
        base_date = datetime.strptime(paid_until, "%Y-%m-%d") if paid_until else datetime.now()
        expiry_date = (base_date + timedelta(days=days)).strftime('%Y-%m-%d')

        await db.execute('UPDATE keys SET expiry_date = ? WHERE key_id = ?', (expiry_date, key_id))
        await db.execute('UPDATE users SET paid_until = ? WHERE telegram_id = ?', (expiry_date, telegram_id))
        await db.commit()

        logging.info(f"Подписка пользователя {telegram_id} продлена до {expiry_date}")
        return True

async def add_key(key_id):
        db = await create_connection()
        await db.execute('INSERT OR IGNORE INTO keys (key_id) VALUES (?)', (key_id,))
        await db.commit()

async def get_all_keys():
        db = await create_connection()
        cursor = await db.execute('SELECT * FROM keys')
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def show_orders():
        db = await create_connection()
        cursor = await db.execute('SELECT * FROM orders')
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    

async def drop_tables():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DROP TABLE IF EXISTS users")
        await db.execute("DROP TABLE IF EXISTS keys")
        await db.commit()



