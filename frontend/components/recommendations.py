import streamlit as st

from frontend.services.recommendation_service import (
    get_recommendations
)


def render_recommendations(trip: dict, access_token: str):

    trip_id = str(trip["id"])

    # 1. Heading
    st.subheader("✨ Discover More")

    # 2. Button
    if st.button(
        "✨ Discover Places",
        key=f"recommendations_{trip_id}"
    ):
        try:
            with st.spinner("Finding amazing places for you..."):

                recommendations = get_recommendations(
                    access_token=access_token,
                    trip_id=trip_id
                )

                st.session_state[
                    f"recommendations_data_{trip_id}"
                ] = recommendations

        except Exception as e:
            st.error(f"Unable to load recommendations: {e}")

    # 3. Fetch stored response
    recommendations_data = st.session_state.get(
        f"recommendations_data_{trip_id}"
    )

    # 4. Category filters
    if recommendations_data:
        recommendations = recommendations_data.get(
            "recommendations", []
        )

        categories = {
            "All": "all",
            "Attractions": "attraction",
            "Food": "food",
            "Hidden Gems": "hidden_gem",
            "Cultural": "cultural"
        }

        selected_category = st.radio(
            "Explore by category",
            options=list(categories.keys()),
            horizontal=True,
            key=f"recommendation_filter_{trip_id}"
        )

        category_value = categories[selected_category]

        if category_value != "all":
            recommendations = [
                item for item in recommendations
                if item["category"] == category_value
            ]

        st.caption(
            f"{len(recommendations)} recommendations found"
        )

        if recommendations:

            for item in recommendations:

                with st.container(border=True):

                    st.markdown(
                        f"### 📍 {item['name']}"
                    )

                    st.caption(
                        item["category"].replace("_", " ").title()
                    )

                    st.write(item["description"])

                    st.write(f"**Location:** {item['location']}")

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write(
                            f"💰 {item['currency']} "
                            f"{item['estimated_cost']:,.0f}"
                        )

                    with col2:
                        st.write(
                            f"⏱️ {item['duration']}"
                        )

                    with col3:
                        st.write(
                            f"🕒 {item['best_time_to_visit']}"
                        )

                    st.info(
                        f"Why visit? {item['reason_to_visit']}"
                    )

        else:
            st.info("No recommendations found in this category.")
    else:
        st.caption("Click Discover Places to generate recommendations.")