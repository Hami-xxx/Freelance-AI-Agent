
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.project_analysis import ProjectAnalysis
from app.modules.projects.repository import ProjectRepository
from app.modules.analysis.repository import AnalysisRepository
from app.modules.analysis.scoring import ProjectScore, score_project
from app.core.exceptions import ProjectNotFoundError

class AnalysisService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProjectRepository(session)
        self.analysis_repository = AnalysisRepository(session)

    def _analyze(self, project) -> ProjectScore:
        return score_project(
            title=project.title,
            description=project.description,
            budget_max=project.budget_max,
            employer_estimated_days=project.employer_estimated_days,
        )

    def _create_analysis_record(
        self,
        project_id: UUID,
        analysis: ProjectScore,
    ) -> ProjectAnalysis:

        return ProjectAnalysis(
            project_id=project_id,
            total_score=analysis.total_score,
            skill_match=analysis.skill_match,
            complexity=analysis.complexity,
            budget_score=analysis.budget_score,
            deadline_score=analysis.deadline_score,
            portfolio_value=analysis.portfolio_value,
            recommendation=analysis.recommendation,
            reasons=analysis.reasons,
        )

    async def analyze_project(
        self,
        project_id: UUID,
    ) -> ProjectScore:

        project = await self.repository.get_by_id(project_id)

        if project is None:
            raise ProjectNotFoundError(
                f"Project with ID {project_id} was not found."
            )

        return self._analyze(project)

    async def analyze_recent_projects(
        self,
        limit: int = 20,
    ) -> list[tuple[UUID, ProjectScore]]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        projects = await self.repository.get_recent(limit=limit)

        results = []

        for project in projects:
            analysis = self._analyze(project)
            results.append((project.id, analysis))

        return results

    async def get_project_analysis(self, project_id: UUID):
        return await self.analysis_repository.get_by_project_id(
            project_id
        )

    async def analyze_unanalyzed_projects(
        self,
        limit: int = 20,
    ) -> list[tuple[UUID, ProjectScore]]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        try:
            projects = await self.repository.get_unanalyzed(
                limit=limit
            )

            results = []
            records = []

            for project in projects:
                analysis = self._analyze(project)

                record = self._create_analysis_record(
                    project_id=project.id,
                    analysis=analysis,
                )

                records.append(record)
                results.append((project.id, analysis))

            if records:
                self.session.add_all(records)
                await self.session.commit()

            return results

        except Exception:
            await self.session.rollback()
            raise

    
    async def get_recommended_projects(
        self,
        limit: int = 20,
        offset: int = 0,
    ):
        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        if offset < 0:
            raise ValueError("Offset cannot be negative.")

        return await self.analysis_repository.get_recommended(
            limit=limit,
            offset=offset,
        )


    async def count_recommended_projects(self) -> int:
        return await self.analysis_repository.count_recommended()