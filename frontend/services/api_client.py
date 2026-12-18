import requests

from frontend.config.settings import API_URL


def api_request(
    method: str,
    endpoint: str,
    access_token: str | None = None,
    **kwargs
):
    url = f"{API_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    headers = kwargs.pop("headers", {})

    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            timeout=15,
            **kwargs
        )

        response.raise_for_status()

        if response.status_code == 204:
            return None

        return response.json()

    except requests.exceptions.HTTPError:
        try:
            message = response.json().get(
                "detail",
                "API request failed"
            )
        except ValueError:
            message = "API request failed"

        raise Exception(message)

    except requests.exceptions.ConnectionError:
        raise Exception("Unable to connect to TravelMate API")

    except requests.exceptions.Timeout:
        raise Exception("API request timed out")



def api_download(
    endpoint: str,
    access_token: str,
    json_data: dict | None = None
):
    url = f"{API_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=json_data,
            timeout=30
        )

        response.raise_for_status()
        return response.content

    except requests.exceptions.HTTPError:
        try:
            message = response.json().get(
                "detail",
                "PDF download failed"
            )
        except ValueError:
            message = "PDF download failed"
        raise Exception(message)

    except requests.exceptions.ConnectionError:
        raise Exception("Unable to connect to TravelMate API")

    except requests.exceptions.Timeout:
        raise Exception("PDF download timed out")