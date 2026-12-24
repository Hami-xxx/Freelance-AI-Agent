import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

class ProjectAnalysis(Base):

    __tablename__ = "project_analyses"

    __table_args__ = (
        CheckConstraint(
            "total_score >= 0 AND total_score <= 100",
            name="ck_project_analyses_total_score",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id"),
        nullable=False,
        index=True,
    )

    total_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    skill_match: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    complexity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    budget_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    deadline_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    portfolio_value: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    recommendation: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    reasons: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )