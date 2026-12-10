import streamlit as st


def initialize_session():
    if "access_token" not in st.session_state:
        st.session_state.access_token = None

    if "user" not in st.session_state:
        st.session_state.user = None


def is_authenticated() -> bool:
    return st.session_state.access_token is not None


def login_session(user_data: dict, token: str):
    st.session_state.user = user_data
    st.session_state.access_token = token


def logout_session():
    st.session_state.user = None
    st.session_state.access_token = None