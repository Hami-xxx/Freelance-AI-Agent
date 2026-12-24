import asyncio
import logging
from uuid import UUID

from app.database.session import AsyncSessionLocal
from app.integrations.karlancer.browser_client import (
    KarlancerBrowserClient,
)
from app.integrations.karlancer.collector import (
    KarlancerCollector,
)
from app.integrations.karlancer.parser import (
    parse_project_data,
)
from app.modules.projects.service import ProjectService
from app.modules.analysis.service import AnalysisService
from app.modules.monitoring.service import MonitoringService

logger = logging.getLogger(__name__)


async def update_execution_status(
    execution_id: UUID,
    status: str,
    error_message: str | None = None,
) -> None:
    async with AsyncSessionLocal() as session:
        monitoring_service = MonitoringService(session)

        await monitoring_service.finish_worker_execution(
            execution_id=execution_id,
            status=status,
            error_message=error_message,
        )


async def run_project_worker() -> dict[str, int]:
    execution_id = None
    browser_client = KarlancerBrowserClient()
    browser_closed = False

    try:
        async with AsyncSessionLocal() as session:
            monitoring_service = MonitoringService(session)
            execution = await monitoring_service.start_worker_execution()
            execution_id = execution.id

        page = await browser_client.start()

        collector = KarlancerCollector()
        raw_projects = await collector.collect_projects(page)

        logger.info(
            "Collected %s projects from Karlancer",
            len(raw_projects),
        )

        parsed_projects = [
            parse_project_data(project)
            for project in raw_projects
        ]

        async with AsyncSessionLocal() as session:
            project_service = ProjectService(session)

            results = await project_service.save_projects(
                parsed_projects
            )

            analysis_service = AnalysisService(session)

            analyses = (
                await analysis_service.analyze_unanalyzed_projects(
                    limit=100
                )
            )

        # بستن مرورگر قبل از ثبت موفقیت
        await browser_client.close()
        browser_closed = True

        new_projects = sum(
            1 for _, is_new in results if is_new
        )

        summary = {
            "collected": len(raw_projects),
            "new": new_projects,
            "duplicates": len(results) - new_projects,
            "analyzed": len(analyses),
        }

        if execution_id is not None:
            await update_execution_status(
                execution_id=execution_id,
                status="SUCCESS",
            )

        logger.info(
            "Project collection completed: %s",
            summary,
        )

        return summary

    except asyncio.CancelledError:
        logger.warning("Project worker was cancelled")

        if execution_id is not None:
            try:
                await update_execution_status(
                    execution_id=execution_id,
                    status="CANCELLED",
                    error_message="Worker execution was cancelled",
                )
            except Exception:
                logger.exception(
                    "Failed to mark worker execution as CANCELLED"
                )

        raise

    except Exception as exc:
        logger.exception("Project collection worker failed")

        if execution_id is not None:
            try:
                await update_execution_status(
                    execution_id=execution_id,
                    status="FAILED",
                    error_message=str(exc),
                )
            except Exception:
                logger.exception(
                    "Failed to mark worker execution as FAILED"
                )

        raise

    finally:
        if not browser_closed:
            try:
                await browser_client.close()
            except Exception:
                logger.exception(
                    "Failed to close Karlancer browser"
                )
