import asyncio
import logging

from app.workers.project_worker import run_project_worker

logger = logging.getLogger(__name__)

DEFAULT_INTERVAL_SECONDS = 30 * 60


async def run_scheduler(
    interval_seconds: int = DEFAULT_INTERVAL_SECONDS,
) -> None:

    if interval_seconds <= 0:
        raise ValueError("Scheduler interval must be greater than zero.")

    logger.info(
        "Project scheduler started. Interval: %s seconds",
        interval_seconds,
    )

    while True:
        try:
            await run_project_worker()

        except Exception:
            logger.exception(
                "Project worker execution failed. "
                "Scheduler will continue."
            )

        logger.info(
            "Next project collection scheduled in %s seconds.",
            interval_seconds,
        )

        await asyncio.sleep(interval_seconds)