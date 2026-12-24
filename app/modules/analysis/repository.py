from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func

from app.database.models import Project, ProjectAnalysis


class AnalysisRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_project_id(
        self,
        project_id: UUID,
    ) -> ProjectAnalysis | None:

        statement = (
            select(ProjectAnalysis)
            .where(ProjectAnalysis.project_id == project_id)
            .order_by(ProjectAnalysis.analyzed_at.desc())
            .limit(1)
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_recent(
        self,
        limit: int = 20,
    ) -> list[tuple[Project, ProjectAnalysis]]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        statement = (
            select(Project, ProjectAnalysis)
            .join(
                ProjectAnalysis,
                ProjectAnalysis.project_id == Project.id,
            )
            .order_by(ProjectAnalysis.analyzed_at.desc())
            .limit(limit)
        )

        result = await self.session.execute(statement)

        return list(result.all())

    async def get_recommended(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[tuple[Project, ProjectAnalysis]]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")

        statement = (
            select(Project, ProjectAnalysis)
            .join(
                ProjectAnalysis,
                ProjectAnalysis.project_id == Project.id,
            )
            .where(ProjectAnalysis.recommendation == "RECOMMENDED")
            .order_by(
                ProjectAnalysis.analyzed_at.desc(),
                ProjectAnalysis.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(statement)

        return list(result.all())

    async def count_recommended(self) -> int:
        statement = (
            select(func.count())
            .select_from(ProjectAnalysis)
            .where(ProjectAnalysis.recommendation == "RECOMMENDED")
        )

        result = await self.session.execute(statement)

        return result.scalar_one()