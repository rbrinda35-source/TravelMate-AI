from pydantic import BaseModel

class CurrentWeatherSchema(BaseModel):
    temperature: float
    humidity: int
    feels_like: float
    weather_code: int
    wind_speed: float


class DailyWeatherSchema(BaseModel):
    date: list[str]
    weather_code: list[int]
    temperature_max: list[float]
    temperature_min: list[float]


class WeatherResponseSchema(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    current: CurrentWeatherSchema
    daily: DailyWeatherSchema
