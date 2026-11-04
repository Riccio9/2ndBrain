from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JournalEntryCreate(BaseModel):
    title: str | None = Field(
        default=None,
        max_length=200,
    )

    content: str = Field(
        min_length=1,
        max_length=20_000,
    )

    mood: int | None = Field(
        default=None,
        ge=1,
        le=10,
    )

    energy: int | None = Field(
        default=None,
        ge=1,
        le=10,
    )

    stress: int | None = Field(
        default=None,
        ge=1,
        le=10,
    )


class JournalEntryResponse(BaseModel):
    id: int
    title: str | None
    content: str
    mood: int | None
    energy: int | None
    stress: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)