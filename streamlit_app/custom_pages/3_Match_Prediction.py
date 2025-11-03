# streamlit_app/pages/3_Match_Prediction.py
import streamlit as st
import pandas as pd
from analytics.ml_model import load_or_train, predict
from analytics.data_enrichment import _canonicalize_deliveries

def run(deliveries: pd.DataFrame, matches: pd.DataFrame):
    st.header("🎯 Match Outcome Prediction")

    if deliveries is None or matches is None:
        st.warning("Required data missing (deliveries or matches).")
        return

    model = load_or_train(matches, deliveries)
    d = _canonicalize_deliveries(deliveries)

    teams = sorted(list(set(d["batting_team"].dropna().unique()) | set(d["bowling_team"].dropna().unique())))
    venues = sorted(matches["venue"].dropna().unique().tolist())

    c1, c2 = st.columns(2)
    with c1:
        team1 = st.selectbox("Select Team 1", teams)
        team2 = st.selectbox("Select Team 2", [t for t in teams if t != team1])
    with c2:
        toss_winner = st.selectbox("Toss Winner", teams)
        toss_decision = st.selectbox("Toss Decision", ["Bat", "Field"])
        venue = st.selectbox("Venue", venues)

    if st.button("🔮 Predict Winner"):
        probs = predict(model, team1, team2, toss_winner, toss_decision, venue, deliveries)
        st.subheader("📊 Win Probability")
        c1, c2 = st.columns(2)
        c1.metric(f"{team1} Win Probability", f"{probs['team1_win_prob']*100:.2f}%")
        c2.metric(f"{team2} Win Probability", f"{probs['team2_win_prob']*100:.2f}%")
