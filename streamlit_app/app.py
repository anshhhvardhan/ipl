import streamlit as st
import importlib.util
from pathlib import Path
import sys
import inspect

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="🏏 IPL Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DARK IPL STYLING WITH HOVER EFFECTS ----------------
st.markdown("""
<style>
:root{
  --bg:#0D1117;
  --panel:#121826;
  --card:#1B2540;
  --card-hover:#223158;
  --text:#EAF0FF;
  --muted:#A9B3CF;
  --gold:#F8D13B;
  --blue:#1639A0;
}

/* App Background */
[data-testid="stAppViewContainer"]{
  background:var(--bg);
  color:var(--text);
}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stSidebar"]{
  background:var(--blue);
  color:white;
}
[data-testid="stSidebar"] *{color:white !important;}

/* Headings */
h1,h2,h3,h4,h5,h6{color:var(--text)!important;}

/* Metrics */
div[data-testid="stMetric"]{
  background:var(--card);
  border-radius:14px;
  padding:16px 14px;
  box-shadow:0 6px 18px rgba(0,0,0,.25);
  border:1px solid rgba(255,255,255,.06);
  transition:transform .12s ease, box-shadow .12s ease, background .12s ease;
}
div[data-testid="stMetric"]:hover{
  transform:translateY(-2px);
  background:var(--card-hover);
  box-shadow:0 10px 22px rgba(0,0,0,.35);
}
div[data-testid="stMetricLabel"]{color:var(--muted)!important;}
div[data-testid="stMetricValue"]{color:var(--text)!important; font-weight:800;}

/* Inputs */
.stSelectbox, .stTextInput, .stNumberInput, .stMultiSelect{
  background:var(--card);
  border-radius:10px;
  border:1px solid rgba(255,255,255,.06);
  color:var(--text);
}
.stSelectbox:hover, .stTextInput:hover, .stNumberInput:hover, .stMultiSelect:hover{
  box-shadow:0 0 0 2px rgba(248,209,59,.2) inset;
}

/* Buttons */
div.stButton>button{
  background:var(--gold)!important;
  color:#0B2040!important;
  border:none;
  border-radius:10px;
  font-weight:800;
  padding:.6rem 1.2rem;
  box-shadow:0 6px 16px rgba(248,209,59,.35);
  transition:all .12s ease;
}
div.stButton>button:hover{
  transform:translateY(-1px);
  filter:brightness(1.05);
  box-shadow:0 10px 22px rgba(248,209,59,.45);
}
div.stButton>button:active{transform:translateY(0);}

/* Sidebar radio buttons */
[data-testid="stSidebar"] [role="radiogroup"] label{
  border-radius:8px; padding:6px 8px;
  transition:background .12s ease, transform .08s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{
  background:rgba(255,255,255,.07);
  transform:translateX(2px);
}

/* DataFrames */
div[data-testid="stDataFrame"]{
  background:var(--card)!important;
  border-radius:12px;
  border:1px solid rgba(255,255,255,.06);
}
div[data-testid="stDataFrame"] thead tr th{background:#0F1830!important;color:var(--text)!important;}
div[data-testid="stDataFrame"] tbody, div[data-testid="stDataFrame"] td{color:var(--text)!important;}
div[data-testid="stDataFrame"] tbody tr:hover{background:rgba(248,209,59,.08)!important;}

/* Expander / Tabs */
.streamlit-expanderHeader{background:var(--card)!important;color:var(--text)!important;}
.stTabs [data-baseweb="tab"]{background:var(--panel);color:var(--muted);}
.stTabs [aria-selected="true"]{color:var(--gold);}

/* Chart backgrounds */
canvas, .js-plotly-plot{background:transparent!important;}
</style>
""", unsafe_allow_html=True)

# ---------------- PATH SETUP ----------------
APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent
for p in (str(ROOT_DIR), str(APP_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

# ---------------- PAGE IMPORTER ----------------
def load_run(filename: str):
    """Dynamically import a Streamlit page script from custom_pages folder."""
    path = APP_DIR / "custom_pages" / filename
    if not path.exists():
        st.error(f"Missing page: {path}")
        return lambda **_: st.error("Page not found.")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, "run", lambda **_: st.error(f"No run() in {filename}"))

# ---------------- LOAD ALL PAGES ----------------
run_home_overview    = load_run("0_Home.py")
run_player_stats     = load_run("1_Player_Stats.py")
run_team_analytics   = load_run("2_Team_Analytics.py")
run_match_prediction = load_run("3_Match_Prediction.py")
run_live_simulation  = load_run("4_Live_Simulation.py")
run_auction_insights = load_run("5_Auction_Insights.py")

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_all_data():
    import pandas as pd
    from analytics.data_enrichment import player_stats_from_deliveries

    data_dir = ROOT_DIR / "data"
    deliveries = matches = players_df = None
    try:
        deliveries = pd.read_csv(data_dir / "deliveries.csv")
        matches = pd.read_csv(data_dir / "matches_cleaned.csv")
        players_df = player_stats_from_deliveries(deliveries)
    except Exception as e:
        st.error(f"⚠️ Data load failed: {e}")
    return {"deliveries": deliveries, "matches": matches, "players_df": players_df}

CTX = load_all_data()

# ---------------- SIDEBAR ----------------
st.sidebar.image("https://documents.iplt20.com//ipl/assets/images/ipl-logo-new-old.png", width=120)
st.sidebar.markdown("## 🧭 Navigation")

page = st.sidebar.radio(
    "",
    [
        "🏠 Home Overview",
        "🏏 Player Stats",
        "📊 Team Analytics",
        "🎯 Match Prediction",
        "🕹️ Live Simulation",
        "💸 Auction Insights"
    ]
)
st.sidebar.markdown("---")
st.sidebar.caption("Built by Ansh Vardhan Singh (25036)| Data from IPL official sources")

# ---------------- HEADER ----------------
st.markdown(
    """
    <div style="
        background-image:url('https://wallpapercave.com/wp/wp9121254.jpg');
        background-size:cover;
        border-radius:12px;
        padding:40px 30px;
        display:flex;
        align-items:center;
        gap:25px;
    ">
        <img src="https://documents.iplt20.com//ipl/assets/images/ipl-logo-new-old.png"
             width="100" style="border-radius:8px;"/>
        <div>
            <h1 style="margin:0;color:#F8D13B;">IPL Analytics Dashboard</h1>
            <p style="margin:0;color:white;font-size:17px;">
                Data-driven insights, predictions, and simulations — built with Streamlit
            </p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)
st.divider()

# ---------------- PAGE DISPATCH ----------------
def call_run(run_fn):
    sig = inspect.signature(run_fn)
    wanted = {k: v for k, v in CTX.items() if k in sig.parameters}
    return run_fn(**wanted)

if page.startswith("🏠"):
    call_run(run_home_overview)
elif page.startswith("🏏"):
    call_run(run_player_stats)
elif page.startswith("📊"):
    call_run(run_team_analytics)
elif page.startswith("🎯"):
    call_run(run_match_prediction)
elif page.startswith("🕹️"):
    call_run(run_live_simulation)
elif page.startswith("💸"):
    run_auction_insights()

# ---------------- FOOTER ----------------
st.markdown("""
<hr style="border:1px solid rgba(255,255,255,0.1)">
<p style='text-align:center;color:#A9B3CF;font-size:0.9em'>
25036 <b>Ansh Vardhan Singh</b> | © 2025 IPL Analytics Dashboard
</p>
""", unsafe_allow_html=True)
