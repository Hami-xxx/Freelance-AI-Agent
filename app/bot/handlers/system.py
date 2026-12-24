import logging
from html import escape

from aiogram import F, Router
from aiogram.filters import BaseFilter
from aiogram.types import Message

from app.bot.filters.admin import AdminFilter
from app.database.session import AsyncSessionLocal
from app.modules.monitoring.service import MonitoringService

logger = logging.getLogger(__name__)

router = Router()
router.message.filter(AdminFilter())


@router.message(F.text == "📊 وضعیت سیستم")
async def system_status_handler(message: Message):
    try:
        async with AsyncSessionLocal() as session:
            service = MonitoringService(session)
            stats = await service.get_dashboard_stats()

        latest = stats.latest_worker_execution

        if latest is None:
            worker_status = "هنوز اجرایی ثبت نشده است."
        else:
            status_labels = {
                "RUNNING": "در حال اجرا",
                "SUCCESS": "موفق",
                "FAILED": "ناموفق",
                "CANCELLED": "لغوشده",
            }

            status = status_labels.get(
                latest.status,
                "نامشخص",
            )

            worker_status = (
                f"وضعیت: <b>{status}</b>\n"
                f"شروع: {latest.started_at:%Y-%m-%d %H:%M:%S}\n"
            )

            if latest.finished_at:
                worker_status += (
                    f"پایان: "
                    f"{latest.finished_at:%Y-%m-%d %H:%M:%S}\n"
                )

            if latest.error_message:
                worker_status += (
                    f"خطا: <code>"
                    f"{escape(latest.error_message[:500])}"
                    f"</code>\n"
                )

        text = (
            "<b>📊 وضعیت سیستم</b>\n\n"
            f"📂 کل پروژه‌ها: {stats.total_projects}\n"
            f"🔍 پروژه‌های تحلیل‌شده: "
            f"{stats.analyzed_projects}\n"
            f"⭐ پروژه‌های پیشنهادی: "
            f"{stats.recommended_projects}\n\n"
            "<b>⚙️ آخرین اجرای Worker</b>\n"
            f"{worker_status}"
        )

        await message.answer(text)

    except Exception:
        logger.exception("Failed to retrieve system status")
        await message.answer(
            "❌ دریافت وضعیت سیستم با خطا مواجه شد."
        )
