# analytics/data_enrichment.py
import pandas as pd

# ---- helpers ---------------------------------------------------------------
def _canonicalize_deliveries(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return a copy of deliveries with canonical column names:
      batsman_runs, batsman, bowler, batting_team, bowling_team, over, ball, player_dismissed, total_runs
    Works with common variants: 'batter', 'dismissed_player', etc.
    """
    df = df.copy()

    # Possible aliases found across IPL datasets
    aliases = {
        "batsman":         ["batsman", "batter", "striker"],
        "batsman_runs":    ["batsman_runs", "batter_runs", "runs_off_bat"],
        "bowler":          ["bowler"],
        "batting_team":    ["batting_team", "bat_team", "team_batting"],
        "bowling_team":    ["bowling_team", "bowl_team", "team_bowling"],
        "over":            ["over", "overs"],
        "ball":            ["ball", "balls", "delivery_number"],
        "player_dismissed":["player_dismissed", "dismissed_player", "wicket_player_out"],
        "total_runs":      ["total_runs", "runs_total", "all_runs"]
    }

    for canon, options in aliases.items():
        if canon in df.columns:
            continue
        for opt in options:
            if opt in df.columns:
                df.rename(columns={opt: canon}, inplace=True)
                break

    # If 'batsman' still missing, we cannot proceed with player batting stats
    if "batsman" not in df.columns:
        # Graceful degrade: invent a column so downstream code doesn't KeyError
        # but also mark it to show a helpful message in UI if needed.
        df["batsman"] = None

    # Ensure totals exist: if total_runs missing, fall back to batsman_runs when available
    if "total_runs" not in df.columns and "batsman_runs" in df.columns:
        df["total_runs"] = df["batsman_runs"]

    # Coerce numeric columns if present
    for col in ["batsman_runs", "total_runs", "over", "ball"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

# ---- public API ------------------------------------------------------------
def player_stats_from_deliveries(deliveries: pd.DataFrame) -> pd.DataFrame:
    """
    Compute batting & bowling aggregated stats from a deliveries table, robust to column name variants.
    """
    if deliveries is None or len(deliveries) == 0:
        return pd.DataFrame(columns=[
            'player','total_runs','balls','strike_rate','fours','sixes','dismissals',
            'batting_avg','wickets','balls_bowled','runs_given','economy','bowling_avg','bowling_sr'
        ])

    d = _canonicalize_deliveries(deliveries)

    # ---- Batting ----
    # Use .size() for ball counts so we don't rely on a 'ball' column being present
    if "batsman_runs" not in d.columns:
        # No batting runs column → return empty shape with correct headers
        bats = pd.DataFrame(columns=['player','total_runs','balls','strike_rate','fours','sixes','dismissals','batting_avg'])
    else:
        bats = (
            d.groupby('batsman')
             .agg(total_runs=('batsman_runs','sum'))
             .reset_index()
             .rename(columns={'batsman':'player'})
        )
        balls = d.groupby('batsman').size().reset_index(name='balls').rename(columns={'batsman':'player'})
        bats = bats.merge(balls, on='player', how='left')

        # fours & sixes
        fours = d.loc[d['batsman_runs']==4].groupby('batsman').size().reset_index(name='fours').rename(columns={'batsman':'player'})
        sixes = d.loc[d['batsman_runs']==6].groupby('batsman').size().reset_index(name='sixes').rename(columns={'batsman':'player'})
        bats = bats.merge(fours, on='player', how='left').merge(sixes, on='player', how='left')
        bats[['fours','sixes']] = bats[['fours','sixes']].fillna(0)

        # dismissals
        if "player_dismissed" in d.columns:
            dismissals = d[d['player_dismissed'].notna()].groupby('player_dismissed').size() \
                         .reset_index(name='dismissals').rename(columns={'player_dismissed':'player'})
            bats = bats.merge(dismissals, on='player', how='left')
        else:
            bats['dismissals'] = 0

        bats['dismissals'] = bats['dismissals'].fillna(0)
        # Rates
        bats['strike_rate'] = (bats['total_runs'] / bats['balls'] * 100).round(2)
        bats['batting_avg'] = bats.apply(
            lambda r: round(r['total_runs']/r['dismissals'], 2) if r['dismissals'] > 0 else None, axis=1
        )

    # ---- Bowling ----
        # ---- Bowling ----
    if "bowler" not in d.columns:
        bowl = pd.DataFrame(columns=['player','runs_given','balls_bowled','wickets','economy','bowling_avg','bowling_sr'])
    else:
        # runs conceded per bowler
        bowl = (
            d.groupby('bowler')
             .agg(runs_given=('total_runs','sum'))
             .reset_index()
             .rename(columns={'bowler': 'player'})
        )

        # balls bowled per bowler
        balls_bowled = (
            d.groupby('bowler')
             .size()
             .reset_index(name='balls_bowled')
             .rename(columns={'bowler': 'player'})
        )
        bowl = bowl.merge(balls_bowled, on='player', how='left')

        # wickets per bowler
        if "player_dismissed" in d.columns:
            wickets = (
                d[d['player_dismissed'].notna()]
                .groupby('bowler')
                .size()
                .reset_index(name='wickets')
                .rename(columns={'bowler': 'player'})
            )
            bowl = bowl.merge(wickets, on='player', how='left')
        else:
            bowl['wickets'] = 0

        bowl['wickets'] = bowl['wickets'].fillna(0)

        # Rates (guard div-by-zero)
        bowl['economy']     = bowl.apply(
            lambda r: round((r['runs_given'] / r['balls_bowled']) * 6, 2)
            if r.get('balls_bowled') and r['balls_bowled'] > 0 else None, axis=1
        )
        bowl['bowling_avg'] = bowl.apply(
            lambda r: round(r['runs_given'] / r['wickets'], 2)
            if r.get('wickets') and r['wickets'] > 0 else None, axis=1
        )
        bowl['bowling_sr']  = bowl.apply(
            lambda r: round(r['balls_bowled'] / r['wickets'], 2)
            if r.get('wickets') and r['wickets'] > 0 else None, axis=1
        )

    # ---- Merge & order ----
    players = pd.merge(bats, bowl, on='player', how='outer', suffixes=('_bat','_bowl'))
    cols = [
        'player','total_runs','balls','strike_rate','fours','sixes','dismissals','batting_avg',
        'wickets','balls_bowled','runs_given','economy','bowling_avg','bowling_sr'
    ]
    for c in cols:
        if c not in players.columns:
            players[c] = None
    return players[cols]

def phase_stats(deliveries: pd.DataFrame):
    """
    Phase summaries with robust column handling.
    """
    if deliveries is None or len(deliveries) == 0:
        return {
            'powerplay_batting': pd.DataFrame(),
            'death_batting': pd.DataFrame(),
            'powerplay_bowling': pd.DataFrame(),
            'death_bowling': pd.DataFrame()
        }

    d = _canonicalize_deliveries(deliveries)

    # guard missing needed cols
    if not {'batting_team','bowling_team','batsman_runs','total_runs','over'}.issubset(d.columns):
        return {
            'powerplay_batting': pd.DataFrame(),
            'death_batting': pd.DataFrame(),
            'powerplay_bowling': pd.DataFrame(),
            'death_bowling': pd.DataFrame()
        }

    pp    = d[(d['over'] >= 1) & (d['over'] <= 6)]
    death = d[(d['over'] >= 16) & (d['over'] <= 20)]

    pp_batting = pp.groupby('batting_team').agg(pp_runs=('batsman_runs','sum'), pp_balls=('batting_team','size')).reset_index()
    pp_batting['pp_run_rate'] = (pp_batting['pp_runs'] / pp_batting['pp_balls'] * 6).round(2)

    death_batting = death.groupby('batting_team').agg(death_runs=('batsman_runs','sum'), death_balls=('batting_team','size')).reset_index()
    death_batting['death_run_rate'] = (death_batting['death_runs'] / death_batting['death_balls'] * 6).round(2)

    pp_bowl = pp.groupby('bowling_team').agg(pp_runs=('total_runs','sum'), pp_balls=('bowling_team','size')).reset_index()
    pp_bowl['pp_econ'] = (pp_bowl['pp_runs'] / pp_bowl['pp_balls'] * 6).round(2)

    death_bowl = death.groupby('bowling_team').agg(death_runs=('total_runs','sum'), death_balls=('bowling_team','size')).reset_index()
    death_bowl['death_econ'] = (death_bowl['death_runs'] / death_bowl['death_balls'] * 6).round(2)

    return {
        'powerplay_batting': pp_batting,
        'death_batting': death_batting,
        'powerplay_bowling': pp_bowl,
        'death_bowling': death_bowl
    }
