# streamlit_app/pages/1_Player_Stats.py
import streamlit as st
import pandas as pd
import numpy as np
from analytics.data_enrichment import player_stats_from_deliveries, _canonicalize_deliveries
import streamlit as st
st.set_page_config(
    page_title="IPL Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------- Safe number helpers ----------
def safe_int(x):
    try:
        return int(np.nan_to_num(x, nan=0))
    except Exception:
        return 0


def safe_float(x, ndigits=2):
    try:
        return round(float(np.nan_to_num(x, nan=0.0)), ndigits)
    except Exception:
        return 0.0


# ---------- Main page ----------
def run(deliveries: pd.DataFrame, players_df: pd.DataFrame = None):
    st.header(" Player Statistics")

    # --- Validation ---
    if deliveries is None or len(deliveries) == 0:
        st.warning("No deliveries data loaded.")
        return

    # Canonicalize to handle 'batter' vs 'batsman'
    d = _canonicalize_deliveries(deliveries)

    # Build players dataframe if not precomputed
    if players_df is None or players_df.empty:
        try:
            players_df = player_stats_from_deliveries(d)
        except Exception as e:
            st.error(f"Could not build player stats: {e}")
            return

    if players_df.empty:
        st.warning("No player stats available. Your CSV might be missing batting/bowling data.")
        st.caption("Detected columns: " + ", ".join(d.columns))
        return

    # --- Player selection ---
    players = sorted(players_df["player"].dropna().unique().tolist())
    if not players:
        st.warning("No player names detected.")
        return

    player_name = st.selectbox("Select a player", players)

    row = players_df[players_df["player"] == player_name].iloc[0].to_dict()

    # --- Layout ---
    st.subheader(f"📋 {player_name}")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total Runs", safe_int(row.get("total_runs")))
        st.metric("Strike Rate", safe_float(row.get("strike_rate")))
        st.metric("Batting Average", safe_float(row.get("batting_avg")))
    with c2:
        st.metric("Fours", safe_int(row.get("fours")))
        st.metric("Sixes", safe_int(row.get("sixes")))
        st.metric("Dismissals", safe_int(row.get("dismissals")))
    with c3:
        st.metric("Wickets", safe_int(row.get("wickets")))
        st.metric("Economy", safe_float(row.get("economy")))
        st.metric("Bowling Average", safe_float(row.get("bowling_avg")))

    st.divider()

    # --- Detailed tables ---
    st.markdown("### Batting Summary")
    bat_cols = [
        "total_runs", "balls", "strike_rate", "fours",
        "sixes", "dismissals", "batting_avg"
    ]
    bat_df = players_df.loc[players_df["player"] == player_name, bat_cols]
    st.dataframe(bat_df, use_container_width=True)

    st.markdown("### Bowling Summary")
    bowl_cols = [
        "wickets", "balls_bowled", "runs_given",
        "economy", "bowling_avg", "bowling_sr"
    ]
    bowl_df = players_df.loc[players_df["player"] == player_name, bowl_cols]
    st.dataframe(bowl_df, use_container_width=True)

    st.caption("If some values appear blank, that player might not have performed that role (bat/bowl).")


# Optional for debugging directly
if __name__ == "__main__":
    st.write("Run this page inside Streamlit (streamlit run streamlit_app/app.py).")
