from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
)


class KarlancerProjectSchema(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        str_strip_whitespace=True,
    )

    external_id: str = Field(
        min_length=1,
        max_length=100,
    )

    title: str = Field(
        min_length=1,
        max_length=500,
    )

    description: str = Field(
        min_length=1,
    )

    budget_min: int | None = Field(
        default=None,
        ge=0,
    )

    budget_max: int | None = Field(
        default=None,
        ge=0,
    )

    employer_estimated_days: int | None = Field(
        default=None,
        gt=0,
    )

    published_at: datetime | None = None

    project_url: HttpUrl


class KarlancerAccountSchema(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        str_strip_whitespace=True,
    )

    account_identifier: str | None = Field(
        default=None,
        max_length=150,
    )


class KarlancerMessageSchema(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        str_strip_whitespace=True,
    )

    external_id: str | None = Field(
        default=None,
        max_length=100,
    )

    content: str = Field(
        min_length=1,
    )

    sent_at: datetime | None = None
