from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.worker_execution import WorkerExecution
from app.modules.monitoring.repository import MonitoringRepository
from app.database.models.worker_execution import WorkerExecution

@dataclass(frozen=True)
class DashboardStats:
    total_projects: int
    analyzed_projects: int
    recommended_projects: int
    latest_worker_execution: WorkerExecution | None


class MonitoringService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = MonitoringRepository(session)


    async def get_dashboard_stats(self) -> DashboardStats:
        total_projects = await self.repository.count_projects()
        analyzed_projects = await self.repository.count_analyzed_projects()
        recommended_projects = (
            await self.repository.count_recommended_projects()
        )

        latest_execution = (
            await self.repository.get_latest_execution()
        )

        return DashboardStats(
            total_projects=total_projects,
            analyzed_projects=analyzed_projects,
            recommended_projects=recommended_projects,
            latest_worker_execution=latest_execution,
        )

    async def start_worker_execution(self) -> WorkerExecution:
        try:
            execution = await self.repository.create_execution()
            await self.session.commit()
            return execution
        except Exception:
            await self.session.rollback()
            raise

    async def finish_worker_execution(
        self,
        execution_id: UUID,
        status: str,
        error_message: str | None = None,
    ) -> WorkerExecution:
        try:
            execution = await self.repository.finish_execution(
                execution_id=execution_id,
                status=status,
                error_message=error_message,
            )
            await self.session.commit()
            return execution
        except Exception:
            await self.session.rollback()
            raise

    async def get_latest_worker_execution(
        self,
    ) -> WorkerExecution | None:
        return await self.repository.get_latest_execution()

    
    async def get_stale_worker_executions(
        self,
        timeout_minutes: int = 60,
    ) -> list[WorkerExecution]:
        return await self.repository.get_stale_executions(
            timeout_minutes=timeout_minutes
        )