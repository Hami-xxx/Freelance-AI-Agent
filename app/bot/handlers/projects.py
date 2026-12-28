from html import escape
from math import ceil
from uuid import UUID

from aiogram import Router
from aiogram.types import Message, CallbackQuery

from app.bot.filters.admin import AdminFilter
from app.bot.keyboards.projects import projects_page_keyboard
from app.database.session import AsyncSessionLocal
from app.modules.projects.service import ProjectService
from app.modules.analysis.service import AnalysisService


router = Router(name="projects")

PAGE_SIZE = 5


async def build_projects_page(page: int):
    async with AsyncSessionLocal() as session:
        project_service = ProjectService(session)

        total_count = await project_service.count_projects()

        if total_count == 0:
            return "هنوز پروژه‌ای در سیستم ثبت نشده است.", None

        total_pages = ceil(total_count / PAGE_SIZE)

        page = max(1, min(page, total_pages))

        offset = (page - 1) * PAGE_SIZE

        projects = await project_service.get_recent_projects(
            limit=PAGE_SIZE,
            offset=offset,
        )

        text = f"<b>📂 فهرست پروژه‌ها</b>\n"
        text += f"صفحه {page} از {total_pages}\n\n"

        for index, project in enumerate(projects, start=1):
            title = escape(project.title)
            project_url = escape(str(project.project_url), quote=True)

            text += (
                f"<b>{index}. {title}</b>\n"
                f"💰 بودجه: {project.budget_max or 'نامشخص'} تومان\n"
                f"⏳ زمان تحویل: "
                f"{project.employer_estimated_days or 'نامشخص'} روز\n"
                f"🔗 <a href='{project_url}'>مشاهده پروژه</a>\n\n"
            )

        keyboard = projects_page_keyboard(
            project_ids=[str(project.id) for project in projects],
            current_page=page,
            total_pages=total_pages,
        )

        return text, keyboard


@router.message(
    AdminFilter(),
    lambda message: message.text == "📂 مشاهده پروژه‌ها",
)
async def show_projects_handler(message: Message) -> None:
    text, keyboard = await build_projects_page(page=1)

    await message.answer(
        text,
        reply_markup=keyboard,
        disable_web_page_preview=True,
    )


@router.callback_query(
    AdminFilter(),
    lambda query: (
        query.data is not None
        and query.data.startswith("all:p:")
    ),
)
async def change_projects_page_handler(
    callback: CallbackQuery,
) -> None:

    try:
        page = int(callback.data.split(":")[2])

        if page < 1:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "شماره صفحه نامعتبر است.",
            show_alert=True,
        )
        return

    if not isinstance(callback.message, Message):
        await callback.answer(
            "امکان ویرایش این پیام وجود ندارد.",
            show_alert=True,
        )
        return

    text, keyboard = await build_projects_page(page)

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        disable_web_page_preview=True,
    )

    await callback.answer()


@router.callback_query(
    AdminFilter(),
    lambda query: (
        query.data is not None
        and query.data.startswith("project_analysis:")
    ),
)
async def show_project_analysis_handler(
    callback: CallbackQuery,
) -> None:

    project_id_text = callback.data.split(":", 1)[1]

    try:
        project_id = UUID(project_id_text)
    except ValueError:
        await callback.answer(
            "شناسه پروژه نامعتبر است.",
            show_alert=True,
        )
        return

    async with AsyncSessionLocal() as session:
        analysis_service = AnalysisService(session)

        analysis = await analysis_service.get_project_analysis(
            project_id
        )

    if analysis is None:
        await callback.answer(
            "برای این پروژه هنوز تحلیلی ثبت نشده است.",
            show_alert=True,
        )
        return

    recommendation_labels = {
        "RECOMMENDED": "مناسب برای ارسال پیشنهاد",
        "REVIEW": "نیازمند بررسی بیشتر",
        "REJECTED": "نامناسب برای ارسال پیشنهاد",
    }

    recommendation = recommendation_labels.get(
        analysis.recommendation,
        analysis.recommendation,
    )

    reasons = "\n".join(
        f"• {escape(str(reason))}"
        for reason in analysis.reasons
    ) or "دلیلی ثبت نشده است."

    text = (
        f"<b>📊 نتیجه تحلیل پروژه</b>\n\n"
        f"🎯 امتیاز کلی: {analysis.total_score}/100\n"
        f"🧩 تطابق مهارت: {analysis.skill_match}/100\n"
        f"⚙️ پیچیدگی: {analysis.complexity}/100\n"
        f"💰 تناسب بودجه: {analysis.budget_score}/100\n"
        f"⏳ تناسب زمان: {analysis.deadline_score}/100\n"
        f"📁 ارزش نمونه‌کار: {analysis.portfolio_value}/100\n\n"
        f"📌 نتیجه: <b>{escape(recommendation)}</b>\n\n"
        f"<b>دلایل:</b>\n{reasons}"
    )

    await callback.message.answer(text)
    await callback.answer()


async def build_recommended_projects_page(page: int):
    async with AsyncSessionLocal() as session:
        analysis_service = AnalysisService(session)

        total_count = await analysis_service.count_recommended_projects()

        if total_count == 0:
            return "هنوز پروژه پیشنهادی‌ای ثبت نشده است.", None

        total_pages = ceil(total_count / PAGE_SIZE)
        page = max(1, min(page, total_pages))

        offset = (page - 1) * PAGE_SIZE

        results = await analysis_service.get_recommended_projects(
            limit=PAGE_SIZE,
            offset=offset,
        )

        text = (
            "<b>⭐ پروژه‌های پیشنهادی</b>\n"
            f"صفحه {page} از {total_pages}\n\n"
        )

        project_ids = []

        for index, (project, analysis) in enumerate(results, start=1):
            project_ids.append(str(project.id))

            title = escape(project.title)
            project_url = escape(str(project.project_url), quote=True)
            budget = (
            f"{project.budget_max:,}"
            if project.budget_max is not None
            else "نامشخص"
            )
            
            text += (
                f"<b>{index}. {title}</b>\n"
                f"🎯 امتیاز: {analysis.total_score}/100\n"
                f"💰 بودجه: {budget} تومان\n"
                f"⏳ زمان تحویل: "
                f"{project.employer_estimated_days or 'نامشخص'} روز\n"
                f"🔗 <a href='{project_url}'>مشاهده پروژه</a>\n\n"
            )

        keyboard = projects_page_keyboard(
            project_ids=project_ids,
            current_page=page,
            total_pages=total_pages,
            list_type="recommended"
        )

        return text, keyboard


@router.message(
    AdminFilter(),
    lambda message: message.text == "⭐ پروژه‌های پیشنهادی",
)
async def show_recommended_projects_handler(
    message: Message,
) -> None:

    text, keyboard = await build_recommended_projects_page(page=1)

    await message.answer(
        text,
        reply_markup=keyboard,
        disable_web_page_preview=True,
    )


@router.callback_query(
    AdminFilter(),
    lambda query: (
        query.data is not None
        and query.data.startswith("recommended:p:")
    ),
)
async def change_recommended_projects_page_handler(
    callback: CallbackQuery,
) -> None:

    try:
        page = int(callback.data.split(":")[2])

        if page < 1:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "شماره صفحه نامعتبر است.",
            show_alert=True,
        )
        return

    if not isinstance(callback.message, Message):
        await callback.answer(
            "امکان ویرایش این پیام وجود ندارد.",
            show_alert=True,
        )
        return

    text, keyboard = await build_recommended_projects_page(page)

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        disable_web_page_preview=True,
    )

    await callback.answer()
