from frontend.services.api_client import api_request


def get_destination_weather(
        destination: str,
        start_date: str,
        end_date: str
):
    return api_request(
        "GET",
        "/weather",
        params={
            "destination": destination,
            "start_date": start_date,
            "end_date": end_date
        }
    )