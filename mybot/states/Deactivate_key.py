from aiogram.fsm.state import State, StatesGroup


class Deactivate_key(StatesGroup):
    telegram_id = State()
