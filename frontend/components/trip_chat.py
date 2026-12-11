import streamlit as st

from frontend.services.chat_service import chat_with_itinerary


def render_trip_chat(trip, access_token):

    trip_id = str(trip["id"])

    if trip_id not in st.session_state.chat_history:
        st.session_state.chat_history[trip_id] = []

    history = st.session_state.chat_history[trip_id]

    st.subheader("💬 Chat with your itinerary")

    # Display previous messages
    for message in history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Chat input
    prompt = st.chat_input(
        "Ask me to modify your itinerary...",
        key=f"chat_input_{trip_id}"
    )

    if prompt:

        previous_history = history.copy()

        history.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Updating your itinerary..."):

                try:
                    response = chat_with_itinerary(
                        access_token=access_token,
                        trip_id=trip_id,
                        message=prompt,
                        history=previous_history
                    )

                    assistant_message = response["message"]

                    history.append({
                        "role": "assistant",
                        "content": assistant_message
                    })

                    st.success(assistant_message)

                    st.session_state.setdefault(
                        "updated_itineraries", {}
                    )[trip_id] = response["updated_itinerary"]

                    st.rerun()
                except Exception as e:
                    st.error(f"Unable to update itinerary: {e}")