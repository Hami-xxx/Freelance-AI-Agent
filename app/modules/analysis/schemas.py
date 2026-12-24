from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProjectAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    project_id: UUID
    total_score: int = Field(ge=0, le=100)
    skill_match: int = Field(ge=0, le=100)
    complexity: int = Field(ge=0, le=100)
    budget_score: int = Field(ge=0, le=100)
    deadline_score: int = Field(ge=0, le=100)
    portfolio_value: int = Field(ge=0, le=100)
    recommendation: str
    reasons: list[str]
    analyzed_at: datetime


class AnalyzedProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    budget_min: int | None
    budget_max: int | None
    employer_estimated_days: int | None
    project_url: str
    analysis: ProjectAnalysisResponse