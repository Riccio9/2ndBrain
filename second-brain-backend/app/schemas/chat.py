from typing import Literal

from pydantic import BaseModel, Field


AgentAction = Literal[
    "none",
    "journal_create",
    "journal_update",
    "journal_delete",
]


ResponseAction = Literal[
    "none",
    "journal_created",
    "journal_updated",
    "journal_deleted",
]


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=20_000,
    )

    conversation_id: int | None = None


class ChatAgentDecision(BaseModel):
    action: AgentAction = "none"

    # IMPORTANTE:
    # il modello può restituire "".
    # Non facciamo fallire tutta la request.
    message: str = Field(
        default="",
        max_length=20_000,
    )

    journal_entry_id: int | None = None

    journal_target_title: str | None = Field(
        default=None,
        max_length=200,
    )

    journal_title: str | None = Field(
        default=None,
        max_length=200,
    )

    journal_content: str | None = Field(
        default=None,
        max_length=20_000,
    )


class ChatResponse(BaseModel):
    conversation_id: int

    message: str

    model: str

    action: ResponseAction = "none"

    journal_entry_id: int | None = None