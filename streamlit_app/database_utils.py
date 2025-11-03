# database_utils.py
import os
import pandas as pd
import streamlit as st

DATA_DIR = "data"

def _path(filename):
    p = os.path.join(DATA_DIR, filename)
    if not os.path.exists(p):
        raise FileNotFoundError(f"File not found: {p}. Put your CSVs in the 'data/' folder.")
    return p

@st.cache_data
def load_deliveries():
    return pd.read_csv(_path("deliveries.csv"))

@st.cache_data
def load_matches():
    return pd.read_csv(_path("matches_cleaned.csv"))

@st.cache_data
def load_teams():
    return pd.read_csv(_path("teams.csv"))

@st.cache_data
def load_players():
    return pd.read_csv(_path("playerlist.csv"))
