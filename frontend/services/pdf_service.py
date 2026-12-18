from frontend.services.api_client import api_download


def download_trip_pdf(
    access_token: str,
    trip_id: str,
    budget_data: dict | None = None
):
    return api_download(
        endpoint=f"/trips/{trip_id}/pdf",
        access_token=access_token,
        json_data=budget_data
    )