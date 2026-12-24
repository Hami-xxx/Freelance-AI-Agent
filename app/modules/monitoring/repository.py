from datetime import datetime, timezone, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.project import Project
from app.database.models.project_analysis import ProjectAnalysis
from app.database.models.worker_execution import WorkerExecution


class MonitoringRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def count_projects(self) -> int:
        statement = select(func.count()).select_from(Project)
        result = await self.session.execute(statement)
        return result.scalar_one()

    async def count_analyzed_projects(self) -> int:
        statement = (
            select(func.count(func.distinct(ProjectAnalysis.project_id)))
            .select_from(ProjectAnalysis)
        )
        result = await self.session.execute(statement)
        return result.scalar_one()

    async def count_recommended_projects(self) -> int:
        statement = (
            select(func.count(func.distinct(ProjectAnalysis.project_id)))
            .select_from(ProjectAnalysis)
            .where(ProjectAnalysis.recommendation == "RECOMMENDED")
        )
        result = await self.session.execute(statement)
        return result.scalar_one()

    async def create_execution(self) -> WorkerExecution:
        execution = WorkerExecution(status="RUNNING")

        self.session.add(execution)
        await self.session.flush()

        return execution

    async def finish_execution(
        self,
        execution_id: UUID,
        status: str,
        error_message: str | None = None,
    ) -> WorkerExecution:
        if status not in {"SUCCESS", "FAILED", "CANCELLED"}:
            raise ValueError("Invalid execution status")
        
        statement = select(WorkerExecution).where(
            WorkerExecution.id == execution_id
        )

        result = await self.session.execute(statement)
        execution = result.scalar_one()

        if execution.status != "RUNNING":
            raise ValueError("Execution is already finished")

        execution.status = status
        execution.finished_at = datetime.now(timezone.utc)
        execution.error_message = error_message[:1000] if error_message else None

        await self.session.flush()

        return execution

    async def get_latest_execution(self) -> WorkerExecution | None:
        statement = (
            select(WorkerExecution)
            .order_by(
                WorkerExecution.started_at.desc(),
                WorkerExecution.id.desc(),
            )
            .limit(1)
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_stale_executions(
        self,
        timeout_minutes: int = 60,
    ) -> list[WorkerExecution]:
        if timeout_minutes <= 0:
            raise ValueError("timeout_minutes must be positive")

        threshold = datetime.now(timezone.utc) - timedelta(
            minutes=timeout_minutes
        )

        statement = (
            select(WorkerExecution)
            .where(
                WorkerExecution.status == "RUNNING",
                WorkerExecution.started_at < threshold,
            )
            .order_by(WorkerExecution.started_at.asc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())

