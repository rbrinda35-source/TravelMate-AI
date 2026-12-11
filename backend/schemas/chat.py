from pydantic import BaseModel, Field
from uuid import UUID
from typing import Literal


class ChatHistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    trip_id: UUID
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatHistoryMessage] = Field(default_factory=list)


class ChatResponse(BaseModel):
    trip_id: UUID
    message: str
    updated_itinerary: dict | None = None