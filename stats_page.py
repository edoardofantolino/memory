"""Statistics page: personal stats of the logged-in player."""

import pandas as pd
import streamlit as st

from auth import get_client
from storage import get_position_stats, get_recent_games

st.title("📊 Your statistics")

client = get_client()
try:
    positions = get_position_stats(client)
    recent = get_recent_games(client, limit=10)
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load statistics: {e}")
    st.stop()

if not positions:
    st.info("No games yet. Play your first game to see your statistics!")
    st.stop()

df = pd.DataFrame(positions).astype(
    {"position": int, "games_played": int, "times_remembered": int, "recall_rate": float}
)
games_played = int(df["games_played"].max())
total_remembered = int(df["times_remembered"].sum())

col1, col2, col3 = st.columns(3)
col1.metric("Games played", games_played)
col2.metric("Total words remembered", total_remembered)
col3.metric("Average per game", f"{total_remembered / games_played:.1f} / 15")

st.subheader("Words remembered by position")
st.caption("How often you remembered the word shown at each position (100% = every game).")
chart_df = df.set_index("position")[["recall_rate"]].rename(columns={"recall_rate": "Recall rate"})
st.bar_chart(chart_df)

st.subheader("Beginning, middle, end")
zones = {"Start (1-5)": (1, 5), "Middle (6-10)": (6, 10), "End (11-15)": (11, 15)}
zone_rows = []
for label, (lo, hi) in zones.items():
    part = df[(df["position"] >= lo) & (df["position"] <= hi)]
    shown = int(part["games_played"].sum())
    remembered = int(part["times_remembered"].sum())
    zone_rows.append({"Zone": label, "Recall rate": remembered / shown if shown else 0.0})
zone_df = pd.DataFrame(zone_rows)
st.bar_chart(zone_df.set_index("Zone"))

st.subheader("Last games")
if recent:
    recent_df = pd.DataFrame(recent)
    recent_df["played_at"] = pd.to_datetime(recent_df["played_at"]).dt.strftime("%Y-%m-%d %H:%M")
    recent_df = recent_df.rename(columns={"played_at": "Date", "remembered_count": "Remembered (of 15)"})
    st.dataframe(recent_df, hide_index=True, use_container_width=True)

with st.expander("Details per position"):
    detail = df.rename(
        columns={
            "position": "Position",
            "games_played": "Games",
            "times_remembered": "Remembered",
            "recall_rate": "Recall rate",
        }
    )
    st.dataframe(detail, hide_index=True, use_container_width=True)
