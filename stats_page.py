"""Statistics page: personal stats of the logged-in player, per game/level."""

import pandas as pd
import streamlit as st

from auth import get_client
from game import GAMES
from storage import get_position_stats, get_recent_games

st.title("📊 Your statistics")

game_key = st.selectbox("Game", list(GAMES), format_func=lambda k: GAMES[k].title)
cfg = GAMES[game_key]

client = get_client()
try:
    positions = get_position_stats(client, game_key)
    recent = get_recent_games(client, game_key, limit=10)
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load statistics: {e}")
    st.stop()

if not positions:
    st.info(f"No {cfg.title} games yet. Play your first game to see your statistics!")
    st.stop()

df = pd.DataFrame(positions).astype(
    {"position": int, "games_played": int, "times_remembered": int, "recall_rate": float}
)
games_played = int(df["games_played"].max())
total_remembered = int(df["times_remembered"].sum())

col1, col2, col3 = st.columns(3)
col1.metric("Games played", games_played)
col2.metric(f"Total {cfg.item_plural} remembered", total_remembered)
col3.metric("Average per game", f"{total_remembered / games_played:.1f} / {cfg.length}")

st.subheader(f"{cfg.item_plural.capitalize()} remembered by position")
if cfg.ordered:
    st.caption("How often you got each position right (100% = every game).")
else:
    st.caption("How often you remembered the item shown at each position (100% = every game).")
chart_df = df.set_index("position")[["recall_rate"]].rename(columns={"recall_rate": "Recall rate"})
st.bar_chart(chart_df)

if cfg.zones:
    st.subheader("Beginning, middle, end")
    zone_rows = []
    for label, lo, hi in cfg.zones:
        part = df[(df["position"] >= lo) & (df["position"] <= hi)]
        shown = int(part["games_played"].sum())
        remembered = int(part["times_remembered"].sum())
        zone_rows.append({"Zone": label, "Recall rate": remembered / shown if shown else 0.0})
    st.bar_chart(pd.DataFrame(zone_rows).set_index("Zone"))

st.subheader("Last games")
if recent:
    recent_df = pd.DataFrame(recent)
    recent_df["played_at"] = pd.to_datetime(recent_df["played_at"]).dt.strftime("%Y-%m-%d %H:%M")
    recent_df = recent_df.rename(
        columns={"played_at": "Date", "remembered_count": f"Remembered (of {cfg.length})"}
    )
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
