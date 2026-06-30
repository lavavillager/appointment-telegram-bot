"""FSM-состояния процесса записи."""
from aiogram.fsm.state import State, StatesGroup


class BookingStates(StatesGroup):
    choosing_service = State()
    choosing_specialist = State()
    choosing_date = State()
    choosing_time = State()
    confirming = State()


class AdminStates(StatesGroup):
    adding_service = State()
    adding_specialist = State()
