from frontend.services.api_client import api_request


def generate_trip_budget(access_token: str, trip_id: str):
    return api_request(
        "POST",
        f"/trips/{trip_id}/budget",
        access_token=access_token
    )