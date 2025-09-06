from aiogram.fsm.state import State, StatesGroup


class Extend_subscribtion(StatesGroup):
    telegram_id = State()
    days = State()
