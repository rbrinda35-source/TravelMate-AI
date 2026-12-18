from pydantic import BaseModel, Field
from typing import Literal


RecommandationCategory = Literal[
    "attraction",
    "food",
    "hidden_gem",
    "cultural"
]


class RecommandationSchema(BaseModel):
    name: str = Field(min_length=2, max_length=150)

    category: RecommandationCategory

    description: str = Field(min_length=10, max_length= 500)

    location: str

    estimated_cost: float = Field(ge=0)

    currency: str = Field(min_length=3, max_length=3)

    best_time_to_visit: str

    duration: str

    reason_to_visit: str = Field(min_length=10, max_length=300)



class RecommendationResponse(BaseModel):
    destination: str
    recommendations: list[RecommandationSchema] = Field(
        min_length=1,
        max_length=10
    )