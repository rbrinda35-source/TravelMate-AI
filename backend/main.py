from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

from uuid import UUID

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models import User, Trip, Itinerary
from backend.dependencies import get_current_user
from backend.schemas.auth import LoginRequest, TokenResponse
from backend.schemas.user import UserCreate, UserResponse
from backend.schemas.trip import TripCreate, TripResponse, TripUpdate
from backend.security import hash_password, verify_password, create_access_token


app = FastAPI(
    title="TravelMate AI",
    description="TravelMate AI is an AI-powered travel planning application that helps users create personalized travel itineraries based on their preferences and interests. It leverages advanced natural language processing and machine learning algorithms to provide recommendations for destinations, accommodations, activities, and more.",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to TravelMate AI Backend! Use the API endpoints to plan your next adventure."}

@app.post("/trips", response_model=TripResponse)
def create_trip(
        trip_data: TripCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
    ):
        new_trip = Trip(
            **trip_data.model_dump(),
            user_id=current_user.id
        )

        db.add(new_trip)
        db.commit()
        db.refresh(new_trip)

        return new_trip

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
    new_trip = Trip(
        user_id=current_user.id,
        **trip_data.model_dump()
        # destination=trip_data.destination,
        # start_date=trip_data.start_date,
        # end_date=trip_data.end_date,
        # budget=trip_data.budget,
        # currency=trip_data.currency.upper()
    )

    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)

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
        