from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.bot.filters.admin import AdminFilter

from app.bot.keyboards.main_menu import main_menu_keyboard

router = Router(name="start")


@router.message(CommandStart(), AdminFilter())
async def start_handler(message: Message) -> None:
    await message.answer(
        "سلام! 👋\n\n"
        "به Freelance AI Agent خوش آمدی.\n"
        "سیستم آماده مدیریت پروژه‌های فریلنسری است.",
        reply_markup=main_menu_keyboard
    )