from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func

from app.database.models import Project

from app.database.models import Project, ProjectAnalysis

class ProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_external_id(
        self,
        external_id: str,
    ) -> Project | None:
        statement = select(Project).where(
            Project.external_id == external_id
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_by_id(
        self,
        project_id: UUID,
    ) -> Project | None:
        statement = select(Project).where(
            Project.id == project_id
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def create(self, project: Project) -> Project:
        self.session.add(project)

        await self.session.flush()

        return project


    async def get_recent(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Project]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")

        statement = (
        select(Project)
        .order_by(Project.first_seen_at.desc(), Project.id.desc())
        .offset(offset)
        .limit(limit)
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())

    async def get_unanalyzed(
        self,
        limit: int = 20,
    ) -> list[Project]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        analysis_exists = (
            select(ProjectAnalysis.id)
            .where(ProjectAnalysis.project_id == Project.id)
            .exists()
        )

        statement = (
            select(Project)
            .where(~analysis_exists)
            .order_by(Project.first_seen_at.desc())
            .limit(limit)
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())

    async def count_projects(self) -> int:
        statement = select(func.count()).select_from(Project)

        result = await self.session.execute(statement)

        return result.scalar_one()