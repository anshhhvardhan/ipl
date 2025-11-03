import streamlit as st
import pandas as pd
import time
from pathlib import Path
from analytics.data_enrichment import player_stats_from_deliveries


def run(deliveries=None, players_df=None):
    st.title("🏏 IPL Analytics Dashboard - Home Overview")
    st.markdown("### Top Performers of the Season")

    # ---------------- LOAD DATA ----------------
    BASE_DIR = Path(__file__).resolve().parents[2]
    data_path = BASE_DIR / "data" / "deliveries.csv"

    if deliveries is None:
        try:
            deliveries = pd.read_csv(data_path)
        except Exception as e:
            st.error(f"❌ Failed to load data: {e}")
            return

    # ---------------- PLAYER STATS ----------------
    ps = player_stats_from_deliveries(deliveries)
    if ps is None or ps.empty:
        st.warning("⚠️ Player stats data not found or is empty.")
        return

    # ---------------- HANDLE COLUMN NAMES ----------------
    cols = [c.lower() for c in ps.columns]
    col_map = dict(zip(cols, ps.columns))
    run_col = col_map.get("runs") or col_map.get("total_runs") or col_map.get("batsman_runs")
    wkt_col = col_map.get("wickets") or col_map.get("total_wickets") or col_map.get("bowler_wickets")

    if not run_col or not wkt_col:
        st.warning(f"⚠️ Could not find 'runs' or 'wickets' columns in dataset.\nAvailable columns: {list(ps.columns)}")
        return

    # ---------------- TOP BATSMEN ----------------
    st.subheader("🧡 Orange Cap - Top Batsmen (by Runs)")
    top_batsmen = ps.sort_values(run_col, ascending=False).head(10)
    st.dataframe(top_batsmen[[col_map.get("player") or "player", run_col]])

    # ---------------- TOP BOWLERS ----------------
    st.subheader("💜 Purple Cap - Top Bowlers (by Wickets)")
    top_bowlers = ps.sort_values(wkt_col, ascending=False).head(10)
    st.dataframe(top_bowlers[[col_map.get("player") or "player", wkt_col]])

    # ---------------- AUTO REFRESH ----------------
    time.sleep(10)
    st.rerun()
