"""Check the archived final-extension results without rerunning simulations."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def validate(folder):
    folder = Path(folder)
    screen = pd.read_csv(folder / "screening.csv")
    trials = pd.read_csv(folder / "qaoa_trials.csv")
    returns = pd.read_csv(folder / "monthly_realized_returns.csv", index_col=0, parse_dates=True)
    for frame, keys, count in [(screen, ["month","risk"],72),
                               (trials,["month","risk","seed"],6)]:
        if len(frame)!=count or frame.duplicated(keys).any() or frame.isna().any().any():
            raise ValueError(f"Invalid row count, duplicates or missing values: {keys}")
    tol = 1e-8
    if not np.allclose(screen.greedy_gap, screen.exact_score-screen.greedy_score, atol=tol, rtol=0):
        raise ValueError("Incorrect greedy gaps")
    if not (screen.exact_score+tol>=screen.local_score).all() or not (screen.local_score+tol>=screen.greedy_score).all():
        raise ValueError("Incorrect classical score ordering")
    hard = screen[screen.greedy_gap>tol]
    expected = {(r.month,r.risk,s) for r in hard.itertuples() for s in (0,1,2)}
    if set(zip(trials.month,trials.risk,trials.seed))!=expected:
        raise ValueError("Hard-case trials do not match the screening grid")
    for method in ("qaoa","random"):
        if not (trials[method+"_score"]<=trials.exact_score+tol).all():
            raise ValueError("Score exceeds exact optimum")
    for method in ("greedy","local","random"):
        if not (trials["beat_"+method]==(trials.qaoa_score>trials[method+"_score"]+tol)).all():
            raise ValueError("Incorrect win flag")
    if not (trials.exact_hit==(abs(trials.qaoa_score-trials.exact_score)<=tol)).all():
        raise ValueError("Incorrect exact-hit flag")
    if not (trials.random_budget==128*trials.optimizer_calls+1024).all():
        raise ValueError("Incorrect random budget")
    if not (trials.valid_shots==1024).all():
        raise ValueError("Invalid shot count")
    if not returns.index.equals(pd.date_range("2022-01-31","2024-06-30",freq="ME")) or not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Invalid monthly returns")
    from portfolio_backtest import summarize_returns
    wealth, summary = summarize_returns(returns)
    for name, calculated in [("classical_wealth.csv",wealth),("classical_backtest_summary.csv",summary)]:
        saved = pd.read_csv(folder/name,index_col=0)
        if list(saved.columns)!=list(calculated.columns) or not np.allclose(saved,calculated,atol=tol,rtol=0):
            raise ValueError(f"Mismatch in {name}")
    print(f"Validated {len(screen)} screens, {len(trials)} trials and {len(returns)} months")
    return screen,trials,returns

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    validate(parser.parse_args().folder)
