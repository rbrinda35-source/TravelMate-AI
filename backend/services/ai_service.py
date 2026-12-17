import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.schemas.itinerary import GeneratedItinerarySchema
from backend.schemas.budget import BudgetBreakdown
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured")

client = genai.Client(
    api_key=GEMINI_API_KEY
)

def generate_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    budget: float | None,
    currency: str
) -> GeneratedItinerarySchema:

    prompt = f"""
    You are an expert travel planner.

    Create a detailed travel itinerary.

    Destination: {destination}
    Start Date: {start_date}
    End Date: {end_date}
    Budget: {budget if budget is not None else "Not specified"} {currency}

    Requirements:
    - Generate one entry for every travel day.
    - Use nearby attractions together.
    - Include morning, afternoon and evening activities.
    - Consider the provided budget.
    - Avoid repeating activities.
    - Each day must have a title.
    - Each activity must have time, activity and location.

    Return JSON in exactly this structure:

    {{
        "destination": "{destination}",
        "days": [
            {{
                "day": 1,
                "title": "Explore the historic city",
                "activities": [
                    {{
                        "time": "Morning",
                        "activity": "Visit a historic attraction",
                        "location": "Attraction name"
                    }}
                ]
            }}
        ]
    }}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GeneratedItinerarySchema
        )
    )

    # print("GEMINI RAW RESPONSE:")
    # print(response.text)
    
    return GeneratedItinerarySchema.model_validate_json(
        response.text
    )


def edit_itinerary(
    current_itinerary: dict,
    history: list,
    message: str
) -> GeneratedItinerarySchema:

    history_text = "\n".join(
        f"{item.role}: {item.content}"
        for item in history
    )

    prompt = f"""
    You are an expert travel planning assistant.

    EXISTING ITINERARY:
    {json.dumps(current_itinerary, indent=2)}

    PREVIOUS CONVERSATION:
    {history_text if history_text else "No previous conversation."}

    USER'S LATEST INSTRUCTION:
    {message}

    Instructions:
    - Modify the existing itinerary according to the user's request.
    - Preserve all unaffected days and activities.
    - Do not unnecessarily regenerate the entire itinerary.
    - Return the COMPLETE updated itinerary.
    - Follow the same JSON structure as the existing itinerary.
    - Return valid JSON only.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    return GeneratedItinerarySchema.model_validate_json(
        response.text
    )


def estimate_budget(
    destination: str,
    start_date: str,
    end_date: str,
    total_budget: float,
    currency: str,
    itinerary: dict
) -> BudgetBreakdown:

    prompt = f"""
    Estimate travel expenses for this trip.

    Destination: {destination}
    Start Date: {start_date}
    End Date: {end_date}
    Total Budget: {total_budget} {currency}

    Itinerary:
    {json.dumps(itinerary, indent=2)}

    Estimate expenses in {currency} for these five categories:
    - accommodation
    - food
    - transport
    - activities
    - miscellaneous

    Return realistic estimated amounts.
    The sum of all categories should not exceed
    the total budget.

    Return only the required structured JSON.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=BudgetBreakdown
        )
    )

    return BudgetBreakdown.model_validate_json(response.text)