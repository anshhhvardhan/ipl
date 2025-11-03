# analytics/ml_model.py
import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

MODEL_FILE = "ipl_model.pkl"

def build_features(matches_df, deliveries_df):
    # compute simple team run rates from deliveries
    tr = deliveries_df.groupby('batting_team').agg(runs=('batsman_runs','sum'), balls=('ball','count')).reset_index()
    tr['overs'] = tr['balls'] / 6
    tr['run_rate'] = tr['runs'] / tr['overs']
    tr = tr[['batting_team','run_rate']]

    rows = []
    matches_df = matches_df.dropna(subset=['winner']).copy()
    for _, r in matches_df.iterrows():
        t1 = r['team1']
        t2 = r['team2']
        rr1 = tr[tr['batting_team']==t1]['run_rate']
        rr2 = tr[tr['batting_team']==t2]['run_rate']
        rr1 = float(rr1.iloc[0]) if not rr1.empty else tr['run_rate'].mean()
        rr2 = float(rr2.iloc[0]) if not rr2.empty else tr['run_rate'].mean()
        rows.append({
            'rr_diff': rr1 - rr2,
            'toss_winner_is_team1': 1 if r.get('toss_winner')==t1 else 0,
            'toss_decision_bat': 1 if str(r.get('toss_decision','')).lower()=='bat' else 0,
            'venue': r.get('venue','Unknown'),
            'winner_is_team1': 1 if r['winner']==t1 else 0
        })
    return pd.DataFrame(rows)

def train_model(matches_df, deliveries_df):
    df = build_features(matches_df, deliveries_df)
    X = df[['rr_diff','toss_winner_is_team1','toss_decision_bat','venue']]
    y = df['winner_is_team1']
    preproc = ColumnTransformer([
        ('venue_ohe', OneHotEncoder(handle_unknown='ignore'), ['venue'])
    ], remainder='passthrough')
    pipe = Pipeline([
        ('pre', preproc),
        ('clf', LogisticRegression(max_iter=1000))
    ])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe.fit(X_train, y_train)
    joblib.dump(pipe, MODEL_FILE)
    return pipe

def load_or_train(matches_df, deliveries_df):
    if os.path.exists(MODEL_FILE):
        try:
            return joblib.load(MODEL_FILE)
        except Exception:
            pass
    return train_model(matches_df, deliveries_df)

def predict(model, team1, team2, toss_winner, toss_decision, venue, deliveries_df):
    tr = deliveries_df.groupby('batting_team').agg(runs=('batsman_runs','sum'), balls=('ball','count')).reset_index()
    tr['overs'] = tr['balls'] / 6
    tr['run_rate'] = tr['runs'] / tr['overs']
    mean_rr = tr['run_rate'].mean()
    rr1 = float(tr[tr['batting_team']==team1]['run_rate'].iloc[0]) if not tr[tr['batting_team']==team1].empty else mean_rr
    rr2 = float(tr[tr['batting_team']==team2]['run_rate'].iloc[0]) if not tr[tr['batting_team']==team2].empty else mean_rr
    rr_diff = rr1 - rr2
    df = pd.DataFrame([{
        'rr_diff': rr_diff,
        'toss_winner_is_team1': 1 if toss_winner==team1 else 0,
        'toss_decision_bat': 1 if str(toss_decision).lower()=='bat' else 0,
        'venue': venue if venue else 'Unknown'
    }])
    probs = model.predict_proba(df)[0]
    return {'team1_win_prob': float(probs[1]), 'team2_win_prob': float(probs[0])}
