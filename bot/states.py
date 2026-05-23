from aiogram.fsm.state import State, StatesGroup


class GoalSetup(StatesGroup):
    waiting_goal = State()
    waiting_feelings = State()
