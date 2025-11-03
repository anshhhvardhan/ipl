import streamlit as st
import pandas as pd
import altair as alt
import numpy as np
from pathlib import Path


# ---------------- SAFE CONVERSIONS ----------------
def safe_int(x):
    try:
        return int(np.nan_to_num(x, nan=0))
    except Exception:
        return 0


def run():
    st.header("💸 IPL Auction Insights")

    # ---------------- UNIVERSAL PATH DETECTION ----------------
    # Automatically locate IPL root directory (2 levels up)
    BASE_DIR = Path(__file__).resolve().parents[2]
    data_path = BASE_DIR / "data" / "IPLPlayerAuctionData.csv"

    # ---------------- LOAD DATA ----------------
    try:
        df = pd.read_csv(data_path)
    except FileNotFoundError:
        st.error(f"❌ Could not find dataset at: {data_path}")
        st.info("Make sure your file is located in IPL/data/IPLPlayerAuctionData.csv")
        return
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return

    # ---------------- CLEANUP ----------------
    df.columns = [c.strip().title() for c in df.columns]

    # Convert numeric safely
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0).astype(int)
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce").fillna(0).astype(int)

    # Drop invalid years (0 or NaN)
    dropped = len(df[df["Year"] == 0])
    df = df[df["Year"] > 0]

    if dropped > 0:
        st.info(f"ℹ️ Ignored {dropped} rows with missing year values.")

    # ---------------- YEAR FILTER ----------------
    years = sorted(df["Year"].unique().tolist(), reverse=True)
    selected_year = st.selectbox("📅 Select Auction Year", ["All Years"] + years)

    if selected_year != "All Years":
        df = df[df["Year"] == selected_year]
        st.success(f"Showing IPL Auction stats for {selected_year}")
    else:
        st.info("Showing combined data for all auction years.")

    st.divider()

    # ---------------- METRIC CARDS ----------------
    total_spend = df["Amount"].sum()
    most_expensive = df.loc[df["Amount"].idxmax()]
    top_spender_team = df.groupby("Team")["Amount"].sum().idxmax()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("💰 Total Spend", f"₹{total_spend/1e7:.2f} Cr")
    with c2:
        st.metric(
            "🏆 Most Expensive Player",
            f"{most_expensive['Player']} (₹{most_expensive['Amount']:,})",
        )
    with c3:
        st.metric("💸 Top Spending Team", top_spender_team)

    st.divider()

    # ---------------- TOP 10 MOST EXPENSIVE ----------------
    st.subheader("🏅 Top 10 Most Expensive Players")
    top10 = df.sort_values("Amount", ascending=False).head(10)
    st.dataframe(top10[["Player", "Team", "Role", "Amount", "Year"]], use_container_width=True)

    chart1 = (
        alt.Chart(top10)
        .mark_bar(color="#F8D13B")
        .encode(
            x=alt.X("Player:N", sort="-y"),
            y=alt.Y("Amount:Q", title="Price (₹)"),
            tooltip=["Player", "Team", "Amount", "Year"],
        )
        .properties(height=400)
    )
    st.altair_chart(chart1, use_container_width=True)

    st.divider()

    # ---------------- TEAM SPENDING ----------------
    st.subheader("💼 Team Spending Overview")
    team_spend = (
        df.groupby("Team", as_index=False)["Amount"]
        .sum()
        .sort_values("Amount", ascending=False)
    )

    chart2 = (
        alt.Chart(team_spend)
        .mark_bar(color="#F39C12")
        .encode(
            x=alt.X("Team:N", sort="-y"),
            y=alt.Y("Amount:Q", title="Total Spend (₹)"),
            tooltip=["Team", "Amount"],
        )
        .properties(height=400)
    )
    st.altair_chart(chart2, use_container_width=True)

    st.divider()

    # ---------------- ROLE-WISE AVERAGE PRICE ----------------
    st.subheader("🎯 Average Player Price by Role")
    role_avg = (
        df.groupby("Role", as_index=False)["Amount"]
        .mean()
        .sort_values("Amount", ascending=False)
    )

    chart3 = (
        alt.Chart(role_avg)
        .mark_bar(color="#27AE60")
        .encode(
            x=alt.X("Role:N", sort="-y"),
            y=alt.Y("Amount:Q", title="Average Price (₹)"),
            tooltip=["Role", "Amount"],
        )
        .properties(height=400)
    )
    st.altair_chart(chart3, use_container_width=True)

    st.divider()
    st.caption(
        "Data Source: IPL Player Auction Dataset | Visuals: Garvit’s IPL Analytics Dashboard © 2025"
    )
