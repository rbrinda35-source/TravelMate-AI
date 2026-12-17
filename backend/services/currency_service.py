import httpx

EXCHANGE_RATE_API = "https://open.er-api.com/v6/latest"


async def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str
):
    url = f"{EXCHANGE_RATE_API}/{from_currency.upper()}"

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url)
        response.raise_for_status()

        data = response.json()

    if data.get("result") != "success":
        raise ValueError("Unable to fetch exchange rates")

    rates = data["rates"]
    rate = rates.get(to_currency.upper())

    if rate is None:
        raise ValueError("Unsupported currency")

    return round(amount * rate, 2)