from frontend.services.api_client import api_request


def get_route(coordinates: list[tuple[float, float]]):
    return api_request(
        "POST",
        "/routes",
        json={
            "coordinates": coordinates
        }
    )