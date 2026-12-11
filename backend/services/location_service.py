import httpx

GEOCODING_API_URL = "https://nominatim.openstreetmap.org/search"

async def get_coordinates(destination: str):
    params= {
        "q": destination,
        "format": "json",
        "limit": 1
    }

    headers = {
        "User-Agent": "TravelMateAI/1.0"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(
            GEOCODING_API_URL,
            params=params,
            headers=headers
        )

        response.raise_for_status()

        results = response.json()

        if not results:
            return None

        return {
            "latitude": float(results[0]['lat']),
            "longitude": float(results[0]['lon']),
        }