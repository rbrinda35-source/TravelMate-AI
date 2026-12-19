
import streamlit as st
from pathlib import Path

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
    layout="wide",
    initial_sidebar_state="expanded"
)


# Load Global CSS
def load_css():
    css_path = Path(__file__).parent / "styles" / "main.css"

    with open(css_path, encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


def main():

    initialize_session()
    load_css()

    if is_authenticated():

        render_dashboard()

        with st.sidebar:
            st.divider()

            if st.button("Logout", use_container_width=True):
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
