import json

from google.genai import types

from backend.services.ai_service import client
from backend.schemas.recommendation import RecommendationResponse


def generate_recommendations(
    destination: str,
    start_date: str,
    end_date: str,
    budget: float | None,
    currency: str,
    itinerary: dict | None = None
) -> RecommendationResponse:

    prompt = f"""
    You are an expert travel recommendation assistant.

    Destination: {destination}
    Start Date: {start_date}
    End Date: {end_date}
    Budget: {budget if budget is not None else "Not specified"} {currency}

    Existing Itinerary:
    {json.dumps(itinerary, indent=2) if itinerary else "Not provided"}

    TASK:
    Generate 8-10 useful travel recommendations.

    Each recommendation must include:
    - name
    - category
    - description
    - location
    - estimated_cost
    - currency
    - best_time_to_visit
    - duration
    - reason_to_visit

    Allowed categories:
    - attraction
    - food
    - hidden_gem
    - cultural

    RULES:
    1. Recommend real places and experiences.
    2. Avoid places already included in the itinerary.
    3. Consider the user's budget.
    4. Keep descriptions concise.
    5. Use realistic estimated costs.
    6. Use the specified currency.
    7. Avoid duplicate recommendations.
    8. Return structured JSON only.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=RecommendationResponse
        )
    )

    return RecommendationResponse.model_validate_json(
        response.text
    )