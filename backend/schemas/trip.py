from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.schemas.itinerary import ItineraryResponse

class TripCreate(BaseModel):
    destination: str = Field(min_length=2, max_length=150)
    start_date: date
    end_date: date
    budget: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")
        return self


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    destination: str
    start_date: date
    end_date: date
    budget: Decimal | None
    currency: str
    created_at: datetime
    updated_at: datetime
    itineraries: list[ItineraryResponse] = Field(default_factory=list)
    
class TripUpdate(TripCreate):
    pass