from pydantic import BaseModel, Field


class BudgetRequest(BaseModel):
    trip_id: str
    total_budget: float = Field(ge=0)
    currency: str = Field(min_length=3, max_length=3)


class BudgetBreakdown(BaseModel):
    accommodation: float = Field(ge=0)
    food: float = Field(ge=0)
    transport: float = Field(ge=0)
    activities: float = Field(ge=0)
    miscellaneous: float = Field(ge=0)


class BudgetResponse(BaseModel):
    currency: str
    total_budget: float
    estimated_total: float
    remaining_budget: float
    daily_budget: float
    daily_estimated_cost: float
    breakdown: BudgetBreakdown