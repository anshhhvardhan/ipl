# streamlit_app/pages/2_Team_Analytics.py
import streamlit as st
import pandas as pd
import altair as alt
from analytics.data_enrichment import phase_stats, _canonicalize_deliveries

def safe_float(x):
    try:
        return round(float(x), 2)
    except Exception:
        return 0.0

def _df_empty(df):
    return df is None or isinstance(df, pd.DataFrame) and df.empty

def run(deliveries: pd.DataFrame):
    st.header("📊 Team Analytics Overview")

    if deliveries is None or len(deliveries) == 0:
        st.warning("No deliveries data loaded.")
        return

    d = _canonicalize_deliveries(deliveries)

    teams = pd.concat([
        d.get("batting_team", pd.Series(dtype=object)),
        d.get("bowling_team", pd.Series(dtype=object))
    ], ignore_index=True).dropna().drop_duplicates().sort_values().tolist()

    if not teams:
        st.error("No teams detected in your dataset.")
        return

    team = st.selectbox("Select a Team", teams, index=0)
    stats = phase_stats(d)

    pp_bat   = stats.get("powerplay_batting", pd.DataFrame())
    death_bat= stats.get("death_batting", pd.DataFrame())
    pp_bowl  = stats.get("powerplay_bowling", pd.DataFrame())
    death_bowl=stats.get("death_bowling", pd.DataFrame())

    st.subheader(f"Performance Summary — {team}")

    c1, c2 = st.columns(2)
    with c1:
        if not _df_empty(pp_bat) and team in pp_bat["batting_team"].values:
            row = pp_bat[pp_bat["batting_team"] == team].iloc[0]
            st.metric("PP Run Rate", safe_float(row["pp_run_rate"]))
        if not _df_empty(death_bat) and team in death_bat["batting_team"].values:
            row = death_bat[death_bat["batting_team"] == team].iloc[0]
            st.metric("Death Run Rate", safe_float(row["death_run_rate"]))
    with c2:
        if not _df_empty(pp_bowl) and team in pp_bowl["bowling_team"].values:
            row = pp_bowl[pp_bowl["bowling_team"] == team].iloc[0]
            st.metric("PP Economy", safe_float(row["pp_econ"]))
        if not _df_empty(death_bowl) and team in death_bowl["bowling_team"].values:
            row = death_bowl[death_bowl["bowling_team"] == team].iloc[0]
            st.metric("Death Economy", safe_float(row["death_econ"]))

    st.divider()
    st.subheader("📈 Powerplay vs Death Over Comparison")

    chart_data = []
    if not _df_empty(pp_bat):
        for _, r in pp_bat.iterrows():
            chart_data.append({"Team": r["batting_team"], "Phase": "Powerplay", "RunRate": r["pp_run_rate"]})
    if not _df_empty(death_bat):
        for _, r in death_bat.iterrows():
            chart_data.append({"Team": r["batting_team"], "Phase": "Death Overs", "RunRate": r["death_run_rate"]})

    if chart_data:
        chart_df = pd.DataFrame(chart_data)
        chart = alt.Chart(chart_df).mark_bar().encode(
            x="Team:N",
            y="RunRate:Q",
            color="Phase:N",
            tooltip=["Team", "Phase", "RunRate"]
        ).properties(height=400)
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("No sufficient phase data for plotting.")
