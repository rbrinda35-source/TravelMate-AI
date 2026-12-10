import streamlit as st

from frontend.services.auth_service import login_user
from frontend.utils.session import login_session


def render_login():

    st.title("Welcome to TravelMate AI")
    st.subheader("Login to your account")

    with st.form("login_form"):

        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if submitted:

        if not email or not password:
            st.warning("Please enter email and password")

        else:
            try:
                response = login_user(
                    email=email,
                    password=password
                )

                login_session(
                    user_data={"email": email},
                    token=response["access_token"]
                )

                st.success("Login successful!")
                st.rerun()

            except Exception as error:
                st.error(str(error))