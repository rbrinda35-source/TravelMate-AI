from frontend.services.api_client import api_request


def get_recommendations(
    access_token: str,
    trip_id: str
):
    return api_request(
        "POST",
        f"/trips/{trip_id}/recommendations",
        access_token=access_token
    )