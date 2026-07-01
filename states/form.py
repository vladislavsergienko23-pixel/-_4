from aiogram.fsm.state import State, StatesGroup

class RequestForm(StatesGroup):
    floor = State()
    location = State()
    description = State()
    photo = State()
