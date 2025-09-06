import aiosqlite
import asyncio

async def print_orders():
    db = await aiosqlite.connect("data.db")
    cursor = await db.execute("SELECT * FROM orders")
    rows = await cursor.fetchall()
    await db.close()

    for row in rows:
        print(row)
asyncio.run(print_orders())
