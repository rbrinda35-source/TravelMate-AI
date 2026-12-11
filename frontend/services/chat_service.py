from frontend.services.api_client import api_request


def chat_with_itinerary(
    access_token: str,
    trip_id: str,
    message: str,
    history: list
):
    payload = {
        "trip_id": trip_id,
        "message": message,
        "history": history
    }

    return api_request(
        "POST",
        "/trips/chat",
        access_token=access_token,
        json=payload
    )