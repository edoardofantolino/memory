"""15 Words - entry point. Run with: streamlit run app.py"""

import streamlit as st

from auth import display_name, current_user, render_auth, sign_out

st.set_page_config(page_title="15 Words", page_icon="🧠", layout="centered")

if current_user() is None:
    st.title("🧠 15 Words")
    render_auth()
    st.stop()

with st.sidebar:
    st.write(f"Logged in as **{display_name()}**")
    st.button("Log out", on_click=sign_out)

pg = st.navigation(
    [
        st.Page("play_page.py", title="Play", icon="🎮", default=True),
        st.Page("stats_page.py", title="Statistics", icon="📊"),
    ]
)
pg.run()
