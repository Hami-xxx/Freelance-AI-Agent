from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Project
from app.integrations.karlancer.schemas import KarlancerProjectSchema
from app.modules.projects.repository import ProjectRepository


class ProjectService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProjectRepository(session)

    async def save_project(
        self,
        project_data: KarlancerProjectSchema,
    ) -> tuple[Project, bool]:

        results = await self.save_projects([project_data])

        return results[0]

    async def save_projects(
        self,
        projects_data: list[KarlancerProjectSchema],
    ) -> list[tuple[Project, bool]]:

        results = []

        try:
            for project_data in projects_data:

                existing_project = (
                    await self.repository.get_by_external_id(
                        project_data.external_id
                    )
                )

                if existing_project is not None:
                    results.append((existing_project, False))
                    continue

                project = Project(
                    external_id=project_data.external_id,
                    title=project_data.title,
                    description=project_data.description,
                    budget_min=project_data.budget_min,
                    budget_max=project_data.budget_max,
                    employer_estimated_days=(
                        project_data.employer_estimated_days
                    ),
                    published_at=project_data.published_at,
                    project_url=str(project_data.project_url),
                    first_seen_at=datetime.now(timezone.utc),
                )

                await self.repository.create(project)

                results.append((project, True))

            await self.session.commit()

            return results
    
        except Exception:
            await self.session.rollback()
            raise

    async def get_recent_projects(
        self,
        limit: int = 5,
        offset: int = 0,
    ):
        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")

        return await self.repository.get_recent(
            limit=limit,
            offset=offset,
        )
    async def count_projects(self) -> int:
        return await self.repository.count_projects()
