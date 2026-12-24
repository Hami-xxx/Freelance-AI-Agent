import asyncio
import logging

from app.core.logging import setup_logging
from app.database.session import close_database
from app.bot.bot import bot, close_bot
from app.bot.dispatcher import setup_dispatcher
from app.workers.scheduler import run_scheduler


async def main() -> None:
    setup_logging()

    logger = logging.getLogger(__name__)

    logger.info("Freelance AI Agent is starting...")

    dispatcher = setup_dispatcher()

    tasks = [
        asyncio.create_task(
            dispatcher.start_polling(bot),
            name="telegram_bot",
        ),
        asyncio.create_task(
            run_scheduler(),
            name="project_scheduler",
        ),
    ]

    try:
        done, pending = await asyncio.wait(
            tasks,
            return_when=asyncio.FIRST_COMPLETED
        )

        for task in done:
            if task.cancelled():
                continue

            exception = task.exception()

            if exception is not None:
                raise exception

        logger.info("Application shutdown requested.")

    except asyncio.CancelledError:
        logger.info("Application cancellation requested.")
        raise

    except Exception:
        logger.exception("Application stopped due to an error")
        raise

    finally:
        for task in tasks:
            if not task.done():
                task.cancel()

        await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

        await close_bot()
        await close_database()

        logger.info("Application shutdown completed.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nFreelance AI Agent stopped.")
