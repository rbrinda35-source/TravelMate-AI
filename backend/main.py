from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from datetime import date
from uuid import UUID
import logging
from io import BytesIO
from fastapi import Body

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models import User, Trip, Itinerary
from backend.dependencies import get_current_user
from fastapi.responses import StreamingResponse
from backend.security import hash_password, verify_password, create_access_token

from backend.schemas.auth import LoginRequest, TokenResponse
from backend.schemas.user import UserCreate, UserResponse
from backend.schemas.trip import TripCreate, TripResponse, TripUpdate
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.schemas.itinerary import GeneratedItinerarySchema
from backend.schemas.weather import (
    WeatherResponseSchema,
    DailyWeatherSchema,
    CurrentWeatherSchema
)
from backend.schemas.route import RouteRequest, RouteResponse
from backend.schemas.budget import BudgetResponse
from backend.schemas.recommendation import RecommendationResponse

from backend.services.ai_service import generate_itinerary, edit_itinerary, estimate_budget
from backend.services.weather_service import get_weather
from backend.services.location_service import get_coordinates
from backend.services.route_service import get_route
from backend.services.budget_service import (
    calculate_budget_summary,
    calculate_category_total
)
from backend.services.pdf_service import generate_trip_pdf
from backend.services.recommendation_service import generate_recommendations

app = FastAPI(
    title="TravelMate AI",
    description="TravelMate AI is an AI-powered travel planning application that helps users create personalized travel itineraries based on their preferences and interests. It leverages advanced natural language processing and machine learning algorithms to provide recommendations for destinations, accommodations, activities, and more.",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to TravelMate AI Backend! Use the API endpoints to plan your next adventure."}

@app.get("/trips", response_model=list[TripResponse])
def get_user_trips(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = (
        select(Trip)
        .where(Trip.user_id == current_user.id)
        .order_by(Trip.created_at.desc())
    )

    trips = db.scalars(statement).all()
    return trips

@app.post("/trips", response_model=TripResponse, status_code=201)
def create_trip(
    trip_data: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Generate itinerary using Gemini
    try:
        generated_itinerary = generate_itinerary(
            destination=trip_data.destination,
            start_date=str(trip_data.start_date),
            end_date=str(trip_data.end_date),
            budget=trip_data.budget,
            currency=trip_data.currency
        )

    except Exception:
        logging.exception("Itinerary generation failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate itinerary"
        )

    # 2. Create the trip
    new_trip = Trip(
        **trip_data.model_dump(),
        user_id=current_user.id
    )

    db.add(new_trip)
    db.flush()

    # 3. Save generated itinerary days
    for day in generated_itinerary.days:
        new_itinerary = Itinerary(
            trip_id=new_trip.id,
            day_number=day.day,
            title=day.title,
            activities=[
                activity.model_dump()
                for activity in day.activities
            ]
        )

        db.add(new_itinerary)

    # 4. Commit trip and itinerary together
    try:
        db.commit()
        db.refresh(new_trip)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save trip and itinerary"
        )

    return new_trip

@app.put("/trips/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: UUID,
    trip_data: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.scalar(
        select(Trip).where(
            Trip.id == trip_id,
            Trip.user_id == current_user.id
        )
    )

    if not trip:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    trip.destination = trip_data.destination
    trip.start_date = trip_data.start_date
    trip.end_date = trip_data.end_date
    trip.budget = trip_data.budget
    trip.currency = trip_data.currency.upper()

    db.commit()
    db.refresh(trip)

    return trip

@app.delete("/trips/{trip_id}")
def deleteTrip(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.scalar( 
        select(Trip).where(
            Trip.id == trip_id,
            Trip.user_id == current_user.id
        ) 
    )

    if not trip:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    db.delete(trip)
    db.commit()

    return{
        "message": "Trip deleted successfully",
        "trip_id": str(trip_id)
    }

@app.post("/auth/register", response_model=UserResponse, status_code=201)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    email = user_data.email.lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = User(
        name=user_data.name,
        email=email,
        password_hash=hash_password(user_data.password)
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return new_user

@app.post("/auth/login", response_model=TokenResponse)
def login_user(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    email = login_data.email.lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user or not verify_password(
        login_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(str(user.id))

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.post("/trips/chat", response_model=ChatResponse)
def chat_with_itinerary(
    chat_data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Find trip belonging to the logged-in user
    trip = db.scalar(
        select(Trip).where(
            Trip.id == chat_data.trip_id,
            Trip.user_id == current_user.id
        )
    )

    if not trip:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    # 2. Fetch all saved itinerary days
    itineraries = db.scalars(
        select(Itinerary).where(
            Itinerary.trip_id == trip.id
        ).order_by(Itinerary.day_number)
    ).all()

    if not itineraries:
        raise HTTPException(
            status_code=404,
            detail="No itinerary found for this trip"
        )

    # 3. Build complete existing itinerary
    current_itinerary = {
        "destination": trip.destination,
        "days": [
            {
                "day": item.day_number,
                "title": item.title,
                "activities": item.activities
            }
            for item in itineraries
        ]
    }

    # 4. Ask Gemini to modify the itinerary
    try:
        updated_itinerary = edit_itinerary(
            current_itinerary=current_itinerary,
            history=chat_data.history,
            message=chat_data.message
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI itinerary editing failed"
        )

    # 5. Map existing database rows by day number
    existing_days = {
        item.day_number: item
        for item in itineraries
    }

    # 6. Update existing days or insert new days
    for day in updated_itinerary.days:

        existing_day = existing_days.get(day.day)

        if existing_day:
            existing_day.title = day.title
            existing_day.activities = [
                activity.model_dump()
                for activity in day.activities
            ]

        else:
            new_day = Itinerary(
                trip_id=trip.id,
                day_number=day.day,
                title=day.title,
                activities=[
                    activity.model_dump()
                    for activity in day.activities
                ]
            )
            db.add(new_day)

    # 7. Save changes
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save updated itinerary"
        )

    # 8. Return updated itinerary
    return ChatResponse(
        trip_id=trip.id,
        message="Itinerary updated and saved successfully",
        updated_itinerary=updated_itinerary.model_dump()
    )


@app.get("/weather", response_model=WeatherResponseSchema)
async def get_destination_weather(
    destination: str,
    start_date: date,
    end_date: date
):
    try:
        if end_date < start_date:
            raise HTTPException(
                status_code=400,
                detail="End date cannot be before start date"
            )
        
        coordinates = await get_coordinates(destination)

        if not coordinates:
            raise HTTPException(
                status_code=404,
                detail="Destination not found"
            )            

        raw_data = await get_weather(
            latitude=coordinates["latitude"],
            longitude=coordinates["longitude"],
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat()
        )

        return {
            "latitude": raw_data["latitude"],
            "longitude": raw_data["longitude"],
            "timezone": raw_data["timezone"],
            "current": {
                "temperature": raw_data["current"]["temperature_2m"],
                "humidity": raw_data["current"]["relative_humidity_2m"],
                "feels_like": raw_data["current"]["apparent_temperature"],
                "weather_code": raw_data["current"]["weather_code"],
                "wind_speed": raw_data["current"]["wind_speed_10m"]
            },
            "daily": {
                "date": raw_data["daily"]["time"],
                "weather_code": raw_data["daily"]["weather_code"],
                "temperature_max": raw_data["daily"]["temperature_2m_max"],
                "temperature_min": raw_data["daily"]["temperature_2m_min"]
            }
        }
    
    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Weather service unavailable: {str(e)}"
        )

@app.get("/locations")
async def get_destination_location(destination: str):

    coordinates = await get_coordinates(destination)

    if not coordinates:
        raise HTTPException(
            status_code=404,
            detail="Destination not found"
        )

    return {
        "destination": destination,
        "latitude": coordinates["latitude"],
        "longitude": coordinates["longitude"]
    }

@app.post("/routes", response_model=RouteResponse)
async def calculate_route(route_data: RouteRequest):

    try:
        route = await get_route(route_data.coordinates)

        if not route:
            raise HTTPException(
                status_code=400,
                detail="Unable to calculate route"
            )

        return route

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Routing service unavailable: {str(e)}"
        )


@app.post("/trips/{trip_id}/budget", response_model=BudgetResponse)
def generate_trip_budget(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.scalar(
        select(Trip).where(
            Trip.id == trip_id,
            Trip.user_id == current_user.id
        )
    )

    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    if trip.budget is None or trip.budget <= 0:
        raise HTTPException(
            status_code=400,
            detail="Please set a valid trip budget first"
        )

    itinerary_days = db.scalars(
        select(Itinerary)
        .where(Itinerary.trip_id == trip.id)
        .order_by(Itinerary.day_number)
    ).all()

    if not itinerary_days:
        raise HTTPException(
            status_code=400,
            detail="No itinerary found for this trip"
        )

    itinerary = [
        {
            "day": day.day_number,
            "title": day.title,
            "activities": day.activities
        }
        for day in itinerary_days
    ]

    number_of_days = (trip.end_date - trip.start_date).days + 1

    breakdown = estimate_budget(
        destination=trip.destination,
        start_date=trip.start_date.isoformat(),
        end_date=trip.end_date.isoformat(),
        total_budget=float(trip.budget),
        currency=trip.currency,
        itinerary=itinerary
    )

    breakdown_data = breakdown.model_dump()
    estimated_total = calculate_category_total(breakdown_data)

    if estimated_total > float(trip.budget):
        raise HTTPException(
            status_code=502,
            detail="AI estimated expenses exceed the trip budget. Please retry."
        )

    summary = calculate_budget_summary(
        total_budget=float(trip.budget),
        estimated_cost=estimated_total,
        number_of_days=number_of_days
    )

    return BudgetResponse(
        currency=trip.currency,
        total_budget=float(trip.budget),
        estimated_total=estimated_total,
        remaining_budget=summary["remaining_budget"],
        daily_budget=summary["daily_budget"],
        daily_estimated_cost=summary["daily_estimated_cost"],
        breakdown=breakdown
    )

@app.post("/trips/{trip_id}/pdf")
def download_trip_pdf(
    trip_id: UUID,
    budget_data: dict | None = Body(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    trip = db.scalar(
        select(Trip).where(
            Trip.id == trip_id,
            Trip.user_id == current_user.id
        )
    )

    if not trip:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    itinerary_days = db.scalars(
        select(Itinerary)
        .where(Itinerary.trip_id == trip.id)
        .order_by(Itinerary.day_number)
    ).all()

    trip_data = {
        "destination": trip.destination,
        "start_date": trip.start_date,
        "end_date": trip.end_date,
        "budget": trip.budget,
        "currency": trip.currency,
        "itineraries": [
            {
                "day_number": day.day_number,
                "title": day.title,
                "activities": day.activities
            }
            for day in itinerary_days
        ]
    }

    # print("PDF ITINERARY DATA:", trip_data["itineraries"])

    pdf_buffer = generate_trip_pdf(
        trip_data,
        budget_data=budget_data
    )

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                f'attachment; filename="TravelMate_{trip.destination}.pdf"'
            )
        }
    )


@app.post(
    "/trips/{trip_id}/recommendations",
    response_model=RecommendationResponse
)
def get_trip_recommendations(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # 1. Fetch trip belonging to logged-in user
    trip = db.scalar(
        select(Trip).where(
            Trip.id == trip_id,
            Trip.user_id == current_user.id
        )
    )

    if not trip:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    # 2. Fetch existing itinerary
    itinerary = {
        "days": [
            {
                "day": item.day_number,
                "title": item.title,
                "activities": item.activities
            }
            for item in trip.itineraries
        ]
    }

    # 3. Generate AI recommendations
    recommendations = generate_recommendations(
        destination=trip.destination,
        start_date=str(trip.start_date),
        end_date=str(trip.end_date),
        budget=float(trip.budget) if trip.budget is not None else None,
        currency=trip.currency,
        itinerary=itinerary
    )

    # 4. Return structured recommendations
    return recommendations