from pydantic import BaseModel, Field


class RouteRequest(BaseModel):
    coordinates: list[tuple[float, float]] = Field(min_length=2)


class RouteResponse(BaseModel):
    distance_km: float
    duration_minutes: float
    geometry: list[list[float]]