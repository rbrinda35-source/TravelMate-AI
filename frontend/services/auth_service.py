from frontend.services.api_client import api_request

def register_user(
        name: str,
        email: str,
        password: str
):
    payload = {
        "name": name,
        "email": email,
        "password": password
    }

    return api_request(
        "POST",
        "auth/register",
        json=payload
    )

def login_user(
        email: str,
        password: str
):

    payload = {
        "email": email,
        "password": password
    }

    return api_request(
        "POST",
        "auth/login",
        json=payload
    )