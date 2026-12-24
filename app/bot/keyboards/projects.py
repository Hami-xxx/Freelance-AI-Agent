from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def project_keyboard(project_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📊 مشاهده تحلیل",
                    callback_data=f"project_analysis:{project_id}",
                )
            ]
        ]
    )

def projects_page_keyboard(
    project_ids: list[str],
    current_page: int,
    total_pages: int,
) -> InlineKeyboardMarkup | None:

    if current_page < 1:
        raise ValueError("Current page must be greater than zero.")

    if total_pages < 1:
        raise ValueError("Total pages must be greater than zero.")

    if current_page > total_pages:
        raise ValueError("Current page cannot exceed total pages.")

    buttons = []
    for index, project_id in enumerate(project_ids, start=1):
        buttons.append([
            InlineKeyboardButton(
                text=f"📊 تحلیل پروژه {index}",
                callback_data=f"project_analysis:{project_id}",
            )
        ])

    navigation_buttons = []

    if current_page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️ صفحه قبل",
                callback_data=f"projects:p:{current_page - 1}",
            )
        )

    if current_page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="صفحه بعد ➡️",
                callback_data=f"projects:p:{current_page + 1}",
            )
        )

    if navigation_buttons:
        buttons.append(navigation_buttons)

    if not buttons:
        return None

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def projects_page_keyboard(
    project_ids: list[str],
    current_page: int,
    total_pages: int,
    list_type: str = "all",
) -> InlineKeyboardMarkup | None:

    if current_page < 1:
        raise ValueError("Current page must be greater than zero.")

    if total_pages < 1:
        raise ValueError("Total pages must be greater than zero.")

    if current_page > total_pages:
        raise ValueError("Current page cannot exceed total pages.")

    if list_type not in {"all", "recommended"}:
        raise ValueError("Invalid project list type.")

    buttons = []

    for index, project_id in enumerate(project_ids, start=1):
        buttons.append([
            InlineKeyboardButton(
                text=f"📊 تحلیل پروژه {index}",
                callback_data=f"project_analysis:{project_id}",
            )
        ])

    navigation_buttons = []

    if current_page > 1:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="⬅️ صفحه قبل",
                callback_data=f"{list_type}:p:{current_page - 1}",
            )
        )

    if current_page < total_pages:
        navigation_buttons.append(
            InlineKeyboardButton(
                text="صفحه بعد ➡️",
                callback_data=f"{list_type}:p:{current_page + 1}",
            )
        )

    if navigation_buttons:
        buttons.append(navigation_buttons)

    if not buttons:
        return None

    return InlineKeyboardMarkup(inline_keyboard=buttons)
