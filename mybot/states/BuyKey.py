from aiogram.fsm.state import State, StatesGroup
import asyncio


class BuyKey(StatesGroup):
    waiting_tariff = State()
