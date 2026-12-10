import streamlit as st

from frontend.services.auth_service import register_user


def render_register():

    st.title("Create Your TravelMate Account")

    with st.form("register_form"):

        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Register",
            use_container_width=True
        )

    if submitted:

        if not all([name, email, password, confirm_password]):
            st.warning("Please fill in all fields")

        elif password != confirm_password:
            st.error("Passwords do not match")

        else:
            try:
                register_user(
                    name=name,
                    email=email,
                    password=password
                )

                st.success("Registration successful! Please login.")

            except Exception as error:
                st.error(str(error))