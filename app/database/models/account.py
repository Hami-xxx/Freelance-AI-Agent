import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    DateTime,
    Enum as SQLAlchemyEnum,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AccountStatus(str, Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    REQUIRES_REAUTHENTICATION = "requires_reauthentication"
    ERROR = "error"


class Account(Base):

    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    platform: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="karlancer",
    )

    account_identifier: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    status: Mapped[AccountStatus] = mapped_column(
        SQLAlchemyEnum(
            AccountStatus,
            name="account_status",
            values_callable=lambda enum: [
                item.value for item in enum
            ],
        ),
        default=AccountStatus.DISCONNECTED,
        nullable=False,
    )

    last_authenticated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    last_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
