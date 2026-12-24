from aiogram import Dispatcher

from app.bot.handlers.start import router as start_router
from app.bot.handlers.projects import router as projects_router
from app.bot.handlers.system import router as system_router


def setup_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(projects_router)
    dp.include_router(system_router)

    return dp
