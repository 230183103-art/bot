from aiogram.fsm.state import State, StatesGroup

class User_information(StatesGroup):
    telegram_id = State()
    
