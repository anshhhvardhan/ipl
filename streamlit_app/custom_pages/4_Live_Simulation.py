# streamlit_app/pages/4_Live_Simulation.py
import streamlit as st
import pandas as pd
import random
import time

def run(deliveries: pd.DataFrame):
    st.header("🕹️ Live Match Simulation")
    st.caption("Simulated over-by-over scoreboard using existing match stats.")

    if deliveries is None or deliveries.empty:
        st.warning("No deliveries data available.")
        return

    teams = sorted(deliveries["batting_team"].dropna().unique().tolist())
    team1 = st.selectbox("Select Team Batting", teams)
    team2 = st.selectbox("Select Team Bowling", [t for t in teams if t != team1])

    overs = st.slider("Number of Overs to Simulate", 1, 20, 5)
    start_btn = st.button("🎬 Start Simulation")

    if start_btn:
        st.subheader(f"🏏 {team1} vs {team2} (Simulated {overs} overs)")
        progress = st.progress(0)
        score, wickets = 0, 0
        ball_count = 0

        placeholder = st.empty()
        for over in range(1, overs + 1):
            for ball in range(1, 7):
                time.sleep(0.4)  # mimic live speed
                outcome = random.choices(
                    population=[0, 1, 2, 3, 4, 6, "W"],
                    weights=[25, 30, 15, 5, 10, 5, 10],
                    k=1
                )[0]
                if outcome == "W":
                    wickets += 1
                else:
                    score += outcome
                ball_count += 1

                placeholder.metric("Current Score", f"{score}/{wickets}")
                progress.progress(min(ball_count / (overs * 6), 1.0))

        st.success(f"Final Score: {team1} {score}/{wickets} in {overs} overs")
