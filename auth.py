"""Supabase client + authentication helpers.

IMPORTANT: the Supabase client holds the logged-in user's session, so it is
created ONCE PER BROWSER SESSION and stored in st.session_state.
Never wrap it in @st.cache_resource: that would share one login between all users.
"""

import streamlit as st
from supabase import Client, create_client


def get_client() -> Client:
    if "sb" not in st.session_state:
        cfg = st.secrets["supabase"]
        st.session_state.sb = create_client(cfg["url"], cfg["key"])
    return st.session_state.sb


def current_user():
    return st.session_state.get("user")


def display_name() -> str:
    user = current_user()
    meta = (user.user_metadata or {}) if user else {}
    name = f"{meta.get('first_name', '')} {meta.get('last_name', '')}".strip()
    return name or (user.email if user else "")


def sign_in(email: str, password: str) -> None:
    res = get_client().auth.sign_in_with_password({"email": email, "password": password})
    st.session_state.user = res.user


def sign_up(email: str, password: str, first_name: str, last_name: str) -> bool:
    """Returns True if the user is logged in right away, False if the email
    must be confirmed first (depends on the Supabase project settings)."""
    res = get_client().auth.sign_up(
        {
            "email": email,
            "password": password,
            "options": {"data": {"first_name": first_name, "last_name": last_name}},
        }
    )
    if res.session is not None:
        st.session_state.user = res.user
        return True
    return False


def sign_out() -> None:
    try:
        get_client().auth.sign_out()
    finally:
        for key in list(st.session_state.keys()):
            del st.session_state[key]


def render_auth() -> None:
    """Login / sign-up forms. Call st.stop() afterwards if the user is not logged in."""
    login_tab, signup_tab = st.tabs(["Log in", "Sign up"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            try:
                sign_in(email.strip(), password)
                st.rerun()
            except Exception as e:  # noqa: BLE001 - show the message from Supabase
                st.error(f"Login failed: {e}")

    with signup_tab:
        with st.form("signup_form"):
            first_name = st.text_input("First name")
            last_name = st.text_input("Last name")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password (min. 6 characters)", type="password", key="signup_pw")
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            if not (first_name.strip() and last_name.strip() and email.strip() and password):
                st.error("Please fill in all fields.")
            else:
                try:
                    if sign_up(email.strip(), password, first_name.strip(), last_name.strip()):
                        st.rerun()
                    else:
                        st.success("Account created! Check your email to confirm it, then log in.")
                except Exception as e:  # noqa: BLE001
                    st.error(f"Sign-up failed: {e}")
