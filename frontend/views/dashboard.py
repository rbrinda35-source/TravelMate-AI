
import streamlit as st
from datetime import date

from frontend.services.trip_service import (
    get_trips,
    create_trip,
    update_trip,
    delete_trip
)
from frontend.services.weather_service import get_destination_weather
from frontend.components.trip_chat import render_trip_chat
from frontend.services.location_service import (
    get_destination_location,
    get_itinerary_locations
)
from frontend.services.route_service import get_route
from frontend.services.budget_service import generate_trip_budget
from frontend.components.map_view import render_map
from frontend.services.pdf_service import download_trip_pdf
from backend.utils.currency import get_currency_symbol
from frontend.components.recommendations import render_recommendations

def render_dashboard():

    access_token = st.session_state.access_token

    st.title("✈️ TravelMate AI")
    st.subheader("Your Travel Dashboard")

    # Initialize edit state
    if "editing_trip_id" not in st.session_state:
        st.session_state.editing_trip_id = None

    # ----------------------------------
    # CREATE NEW TRIP
    # ----------------------------------

    st.subheader("Create a New Trip")

    with st.form("create_trip_form"):

        destination = st.text_input("Destination")

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date.today()
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date.today()
            )

        col3, col4 = st.columns(2)

        with col3:
            budget = st.number_input(
                "Budget (Optional)",
                min_value=0.0,
                value=0.0,
                step=1000.0
            )

        with col4:
            currency = st.selectbox(
                "Currency",
                ["INR", "USD", "EUR", "GBP"]
            )

        submitted = st.form_submit_button(
            "Create Trip",
            use_container_width=True
        )

        if submitted:

            if not destination.strip():
                st.error("Please enter a destination.")

            elif end_date < start_date:
                st.error("End date cannot be before start date.")

            else:
                trip_data = {
                    "destination": destination.strip(),
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "budget": budget if budget > 0 else None,
                    "currency": currency
                }

                try:
                    create_trip(access_token, trip_data)

                    st.success("Trip created successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to create trip: {e}")

    st.divider()

    # ----------------------------------
    # FETCH SAVED TRIPS
    # ----------------------------------

    st.subheader("My Saved Trips")

    try:
        trips = get_trips(access_token)

    except Exception as e:
        st.error(f"Unable to load trips: {e}")
        return

    if not trips:
        st.info("No trips yet. Create your first trip above!")

    else:

        for trip in trips:

            with st.container(border=True):

                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    st.subheader(f"📍 {trip['destination']}")

                    st.write(
                        f"**Travel Dates:** "
                        f"{trip['start_date']} → {trip['end_date']}"
                    )

                    if trip["budget"] is not None:
                        st.write(
                            f"**Budget:** "
                            f"{trip['budget']} {trip['currency']}"
                        )
                    else:
                        st.write("**Budget:** Not specified")

                with col2:
                    if st.button(
                        "✏️ Edit",
                        key=f"edit_{trip['id']}",
                        use_container_width=True
                    ):
                        st.session_state.editing_trip_id = trip["id"]
                        st.rerun()

                with col3:
                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{trip['id']}",
                        use_container_width=True
                    ):
                        try:
                            delete_trip(access_token, trip["id"])

                            if st.session_state.editing_trip_id == trip["id"]:
                                st.session_state.editing_trip_id = None

                            st.success("Trip deleted successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Unable to delete trip: {e}")

                
                
                with st.expander("🌤️ View Detailed Weather", expanded=False):

                    try:
                        weather = get_destination_weather(
                            destination=trip["destination"],
                            start_date=trip["start_date"],
                            end_date=trip["end_date"]
                        )

                        current = weather["current"]

                        st.markdown("#### Current Weather")

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Temperature",
                            f"{current['temperature']} °C"
                        )

                        col2.metric(
                            "Feels Like",
                            f"{current['feels_like']} °C"
                        )

                        col3.metric(
                            "Humidity",
                            f"{current['humidity']}%"
                        )

                        st.caption(
                            f"Wind Speed: {current['wind_speed']} km/h"
                        )

                        st.divider()

                        st.markdown("#### 🧳 Trip Date Forecast")

                        daily = weather["daily"]

                        weather_conditions = {
                            0: ("☀️", "Clear sky"),
                            1: ("🌤️", "Mainly clear"),
                            2: ("⛅", "Partly cloudy"),
                            3: ("☁️", "Overcast"),
                            45: ("🌫️", "Fog"),
                            48: ("🌫️", "Fog"),
                            51: ("🌦️", "Light drizzle"),
                            53: ("🌦️", "Drizzle"),
                            55: ("🌧️", "Heavy drizzle"),
                            61: ("🌧️", "Slight rain"),
                            63: ("🌧️", "Moderate rain"),
                            65: ("🌧️", "Heavy rain"),
                            71: ("🌨️", "Slight snow"),
                            73: ("🌨️", "Moderate snow"),
                            75: ("❄️", "Heavy snow"),
                            80: ("🌦️", "Rain showers"),
                            81: ("🌧️", "Rain showers"),
                            82: ("⛈️", "Heavy showers"),
                            95: ("⛈️", "Thunderstorm"),
                            96: ("⛈️", "Thunderstorm with hail"),
                            99: ("⛈️", "Heavy thunderstorm")
                        }

                        for i, forecast_date in enumerate(daily["date"]):

                            code = daily["weather_code"][i]
                            min_temp = daily["temperature_min"][i]
                            max_temp = daily["temperature_max"][i]

                            icon, condition = weather_conditions.get(
                                code,
                                ("🌡️", "Unknown")
                            )

                            col1, col2, col3 = st.columns(3)

                            col1.write(f"**{forecast_date}**")
                            col2.write(f"{icon} {condition}")
                            col3.write(f"**{min_temp}°C / {max_temp}°C**")

                        st.caption("Temperatures: Min / Max")

                    except Exception as e:
                        st.warning(f"Weather unavailable: {e}")


                st.divider()

                st.markdown("### 🗺️ Generated Itinerary")

                itineraries = trip.get("itineraries", [])

                if itineraries:
                    for day in itineraries:
                        with st.expander(
                            f"Day {day['day_number']}: {day['title']}"
                        ):
                            for activity in day["activities"]:
                                st.markdown(
                                    f"**{activity['time']}** — {activity['activity']}" 
                                )
                                st.caption(f"📍{activity['location']}")
                else:
                    st.info("No itinerary available for this trip yet.")                            

                # Destination Map
                with st.expander("📌 View Destination Map"):
                    try:
                        location = get_destination_location(
                            trip["destination"]
                        )

                        itineraries = trip.get("itineraries", [])

                        attraction_locations = get_itinerary_locations(
                            itineraries,
                            trip["destination"]
                        )

                        # Calculate routes separately for each day
                        route_geometries = []
                        total_distance = 0

                        for day in itineraries:

                            day_number = day["day_number"]

                            day_locations = [
                                place
                                for place in attraction_locations
                                if place["day"] == day_number
                            ]

                            if len(day_locations) < 2:
                                continue

                            coordinates = [
                                (place["latitude"], place["longitude"])
                                for place in day_locations
                            ]

                            try:
                                route = get_route(coordinates)

                                if route:
                                    route_geometries.append(route["geometry"])
                                    total_distance += route["distance_km"]

                            except Exception as e:
                                st.warning(f"Day {day_number} route unavailable: {e}")

                        render_map(
                            latitude=location["latitude"],
                            longitude=location["longitude"],
                            destination=trip["destination"],
                            locations=attraction_locations,
                            route_geometries=route_geometries
                        )

                        if route_geometries:
                            st.metric(
                                "Total Road Distance",
                                f"{total_distance:.2f} km"
                            )

                    except Exception as e:
                        st.warning(f"Map unavailable: {e}")

                # Budget
                with st.expander("💰 Budget Breakdown", expanded=False):

                    if st.button(
                        "Generate Budget",
                        key=f"generate_budget_{trip['id']}"
                    ):
                        try:
                            with st.spinner("Estimating your travel expenses..."):
                                budget_data = generate_trip_budget(
                                    access_token=access_token,
                                    trip_id=trip["id"]
                                )

                            st.session_state[f"budget_{trip['id']}"] = budget_data
                            st.success("Budget estimation completed!")

                        except Exception as e:
                            st.error(f"Unable to generate budget: {e}")

                    budget_data = st.session_state.get(f"budget_{trip['id']}")
                    
                    if budget_data:
                        symbol = get_currency_symbol(budget_data["currency"])

                        col1, col2, col3 = st.columns(3)

                        col1.metric("Total Budget", f"{symbol}{budget_data['total_budget']:,.2f}")
                        col2.metric("Estimated Cost", f"{symbol}{budget_data['estimated_total']:,.2f}")
                        col3.metric("Remaining", f"{symbol}{budget_data['remaining_budget']:,.2f}")

                        st.subheader("Daily Budget")

                        col1, col2 = st.columns(2)

                        col1.metric("Daily Budget", f"{symbol}{budget_data['daily_budget']:,.2f}")
                        col2.metric("Daily Estimated Cost", f"{symbol}{budget_data['daily_estimated_cost']:,.2f}")

                        st.subheader("Expense Breakdown")

                        for category, amount in budget_data["breakdown"].items():
                            st.write(f"**{category.replace('_', ' ').title()}**: {symbol}{amount:,.2f}")                                                

                # Download PDF
                st.divider()

                if st.button(
                    "📄 Generate Trip PDF",
                    key=f"generate_pdf_{trip['id']}"
                ):
                    try:
                        with st.spinner("Generating your travel PDF..."):

                            budget_data = st.session_state.get(f"budget_{trip['id']}")

                            pdf_bytes = download_trip_pdf(
                                access_token=access_token,
                                trip_id=trip["id"],
                                budget_data=budget_data
                            )

                        st.download_button(
                            label="⬇️ Download PDF",
                            data=pdf_bytes,
                            file_name=f"TravelMate_{trip['destination']}.pdf",
                            mime="application/pdf",
                            key=f"download_pdf_{trip['id']}"
                        )

                    except Exception as e:
                        st.error(f"Unable to generate PDF: {e}")

                # Recommandation
                render_recommendations(
                    trip=trip,
                    access_token=access_token
                )

                # Chat
                render_trip_chat(
                    trip=trip,
                    access_token=access_token
                )

                
    # ----------------------------------
    # EDIT EXISTING TRIP
    # ----------------------------------

    editing_trip = next(
        (
            trip for trip in trips
            if trip["id"] == st.session_state.editing_trip_id
        ),
        None
    )

    if editing_trip:

        st.divider()
        st.subheader(f"✏️ Edit Trip: {editing_trip['destination']}")

        with st.form("edit_trip_form"):

            updated_destination = st.text_input(
                "Destination",
                value=editing_trip["destination"]
            )

            col1, col2 = st.columns(2)

            with col1:
                updated_start_date = st.date_input(
                    "Start Date",
                    value=date.fromisoformat(editing_trip["start_date"])
                )

            with col2:
                updated_end_date = st.date_input(
                    "End Date",
                    value=date.fromisoformat(editing_trip["end_date"])
                )

            col3, col4 = st.columns(2)

            with col3:
                updated_budget = st.number_input(
                    "Budget (Optional)",
                    min_value=0.0,
                    value=float(editing_trip["budget"] or 0),
                    step=1000.0
                )

            currencies = ["INR", "USD", "EUR", "GBP"]

            current_currency = editing_trip["currency"]

            if current_currency not in currencies:
                currencies.append(current_currency)

            with col4:
                updated_currency = st.selectbox(
                    "Currency",
                    currencies,
                    index=currencies.index(current_currency)
                )

            col5, col6 = st.columns(2)

            with col5:
                save = st.form_submit_button(
                    "Save Changes",
                    use_container_width=True
                )

            with col6:
                cancel = st.form_submit_button(
                    "Cancel",
                    use_container_width=True
                )

            if save:

                if not updated_destination.strip():
                    st.error("Please enter a destination.")

                elif updated_end_date < updated_start_date:
                    st.error("End date cannot be before start date.")

                else:

                    updated_trip_data = {
                        "destination": updated_destination.strip(),
                        "start_date": updated_start_date.isoformat(),
                        "end_date": updated_end_date.isoformat(),
                        "budget": (
                            updated_budget if updated_budget > 0 else None
                        ),
                        "currency": updated_currency
                    }

                    try:
                        update_trip(
                            access_token,
                            editing_trip["id"],
                            updated_trip_data
                        )

                        st.session_state.editing_trip_id = None
                        st.success("Trip updated successfully!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Unable to update trip: {e}")

            if cancel:
                st.session_state.editing_trip_id = None
                st.rerun()
