import httpx

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

async def get_weather(
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str
):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "auto",
    }


    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(
            WEATHER_API_URL,
            params=params
        )

        response.raise_for_status()

        return response.json()