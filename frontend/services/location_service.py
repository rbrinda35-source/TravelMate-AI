from frontend.services.api_client import api_request

import streamlit as st
import time


def get_destination_location(destination: str):
    return api_request(
        "GET",
        "/locations",
        params={
            "destination": destination
        }
    )

@st.cache_data(ttl=86400)
def get_cached_locations(destination: str):
    return get_destination_location(destination)


def get_itinerary_locations(itineraries: list, destination: str):
    locations = []
    seen = set()

    for day in itineraries:
        for activity in day.get("activities", []):
            place_name = activity.get("location", "").strip()

            if not place_name or place_name in seen:
                continue

            seen.add(place_name)

            try:
                query = f"{place_name}, {destination}"
                coordinates = get_cached_locations(query)

                if coordinates:
                    locations.append({
                        "name": place_name,
                        "latitude": coordinates["latitude"],
                        "longitude": coordinates["longitude"],
                        "day": day["day_number"]
                    })

                # Respect Nominatim's public usage policy.
                time.sleep(1)

            except Exception:
                continue
            
    return locations