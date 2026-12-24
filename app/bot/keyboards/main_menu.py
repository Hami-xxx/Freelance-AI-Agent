from aiogram.types import (
    KeyboardButton,
    ReplyKeyboardMarkup,
)

main_menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📂 مشاهده پروژه‌ها"),
        ],
        [
            KeyboardButton(text="⭐ پروژه‌های پیشنهادی"),
            KeyboardButton(text="📊 وضعیت سیستم"),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="یک بخش را انتخاب کن...",
)