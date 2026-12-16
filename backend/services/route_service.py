import httpx

OSRM_ROUTE_URL = "https://router.project-osrm.org/route/v1/driving"


async def get_route(coordinates: list[tuple[float, float]]):
    if len(coordinates) < 2:
        return None

    coordinate_string = ";".join(
        f"{longitude},{latitude}"
        for latitude, longitude in coordinates
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false"
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(
            f"{OSRM_ROUTE_URL}/{coordinate_string}",
            params=params
        )

        response.raise_for_status()
        data = response.json()

    if data["code"] != "Ok":
        return None

    route = data["routes"][0]

    return {
        "distance_km": round(route["distance"] / 1000, 2),
        "duration_minutes": round(route["duration"] / 60, 2),
        "geometry": route["geometry"]["coordinates"]
    }