from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ActivitySchema(BaseModel):
    time: str
    activity: str
    location: str


class ItineraryDaySchema(BaseModel):
    day: int = Field(ge=1)
    title: str
    activities: list[ActivitySchema]


class GeneratedItinerarySchema(BaseModel):
    destination: str
    days: list[ItineraryDaySchema]


class ItineraryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    trip_id: UUID
    day_number: int
    title: str
    activities: list[ActivitySchema]
    created_at: datetime