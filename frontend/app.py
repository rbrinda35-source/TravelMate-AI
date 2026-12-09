import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="TravelMate AI",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ TravelMate AI")

st.subheader("Your Personal AI Travel Planner")

st.subheader("Create a Test Trip")

destination = st.text_input("Destination")
days = st.number_input("Number of Days", min_value=1, step=1)
budget = st.number_input("Budget", min_value=0.0)

if st.button("Create Trip"):

    if not destination.strip():
        st.warning("Please enter a destination.")

    else:
        trip_data = {
            "destination": destination,
            "days": days,
            "budget": budget if budget > 0 else None
        }

        try:
            response = requests.post(
                "http://127.0.0.1:8000/trips",
                json=trip_data,
                timeout=5
            )

            if response.status_code == 200:
                st.success("Trip created successfully!")
                st.json(response.json())
            else:
                st.error(f"Something went wrong: {response.status_code}")

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend.")

