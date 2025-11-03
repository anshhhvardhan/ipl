Finsight IPL — Streamlit Edition (simple)

1) Place CSV files in the data/ folder:
   - deliveries.csv
   - matches_cleaned.csv
   - teams.csv
   - playerlist.csv

2) Create virtualenv (optional) and install:
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt

3) Run:
   streamlit run streamlit_app/app.py

Docker (optional):
   docker build -t finsight_ipl .
   docker run -p 8501:8501 -v "$(pwd)/data":/app/data finsight_ipl
