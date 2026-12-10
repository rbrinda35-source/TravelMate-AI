from frontend.services.api_client import api_request



def get_trips(access_token:str):
    return api_request(
        "GET",
        "/trips",
        access_token=access_token
    )


def create_trip(access_token: str, trip_data: dict):
    return api_request(
        "POST",
        "/trips",
        access_token=access_token,
        json=trip_data
    )

def update_trip(access_token: str, trip_id: str, trip_data: dict):
    return api_request(
        "PUT",
        f"/trips/{trip_id}",
        access_token=access_token,
        json=trip_data
    )

def delete_trip(access_token: str, trip_id: str):
    return api_request(
        "DELETE",
        f"/trips/{trip_id}",
        access_token=access_token
    )