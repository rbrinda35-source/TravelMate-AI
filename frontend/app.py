import streamlit as st

from frontend.utils.session import (
    initialize_session,
    is_authenticated,
    logout_session
)

from frontend.views.login import render_login
from frontend.views.register import render_register
from frontend.views.dashboard import render_dashboard

st.set_page_config(
    page_title="TravelMate AI",
    page_icon="✈️",
    layout="wide"
)

initialize_session()

def main():

    if is_authenticated():

        render_dashboard()

        if st.button("Logout"):
            logout_session()
            st.rerun()

    else:

        page = st.radio(
            "Authentication",
            ["Login", "Registration"],
            horizontal=True
        )

        if page == "Login":
            render_login()

        else:
            render_register()


if __name__ == "__main__":
    main()

