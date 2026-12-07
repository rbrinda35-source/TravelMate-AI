from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="TravelMate AI",
    description="TravelMate AI is an AI-powered travel planning application that helps users create personalized travel itineraries based on their preferences and interests. It leverages advanced natural language processing and machine learning algorithms to provide recommendations for destinations, accommodations, activities, and more.",
    version="1.0.0"
)

class Trip(BaseModel):
    destination: str
    days: int
    budget: Optional[float] = None

@app.get("/")
def home():
    return {"message": "Welcome to TravelMate AI Backend! Use the API endpoints to plan your next adventure."}

@app.post("/trips")
def create_trip(trips: Trip):
    return {
        "message": "Trip created successfully!",
        "trip_details": trips
    }