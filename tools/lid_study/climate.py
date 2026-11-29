"""Lid-breakout climate (Nov 29, 2026; Adam: "track the number of these setups over time to measure market conditions ... if there are a
lot of them most become successful because it's the environment for them?"). Uses tools/lid_study/trades.csv (run.py first).
Per week, known at that Friday's close (no look-ahead):
  count  = new lid breakouts that week (and its 4-week sum)
  holding = of breakouts in the previous 8 weeks, the share whose exit hasn't happened yet or exited up (still working at this Friday)
Then: do breakouts entered in high-count / high-holding weeks do better? And SPY's next 4 weeks by bucket."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, ".")
from breadth import store
need = int(sys.argv[1]) if len(sys.argv) > 1 else 2
T = pd.read_csv("tools/lid_study/trades.csv", parse_dates=["date"]); T = T[T.need == need].copy()
T["exit_date"] = T.date + pd.to_timedelta(T.weeks * 7, unit="D")
weeks = pd.date_range(T.date.min(), T.date.max(), freq="W-FRI")
b = store.load_bars(); b["date"] = pd.to_datetime(b["date"])
spy = b[b.ticker == "SPY"].set_index("date").c.sort_index(); spyw = spy.resample("W-FRI").last()
rows = []
for w in weeks:
    new = T[T.date == w]
    prior = T[(T.date < w) & (T.date >= w - pd.Timedelta(weeks=8))]
    # at Friday w: still open (exit after w) counts as holding if it hasn't exited; exited trades count by sign of their result
    still = prior[prior.exit_date > w]; done = prior[prior.exit_date <= w]
    hold = (len(still) + (done.ret > 0).sum()) / len(prior) if len(prior) >= 5 else np.nan
    f4 = spyw.shift(-4).get(w) / spyw.get(w) - 1 if w in spyw.index else np.nan
    rows.append({"week": w, "count": len(new), "holding": hold, "fwd_ret_new": new.ret.mean() if len(new) else np.nan,
                 "win_new": (new.ret > 0).mean() if len(new) else np.nan, "spy_next4": f4})
W = pd.DataFrame(rows).set_index("week")
W["count4"] = W["count"].rolling(4).sum()
W = W.dropna(subset=["count4"])
def tab(col, q=3):
    X = W.dropna(subset=[col]).copy()
    X["bucket"] = pd.qcut(X[col].rank(method="first"), q, labels=["low", "mid", "high"])
    out = []
    for k, x in X.groupby("bucket", observed=True):
        tr = T[T.date.isin(x.index)]
        out.append(f"  {col} {k:4s} ({x[col].min():.2f}-{x[col].max():.2f}, {len(x)} wks): breakouts {len(tr):4d} | win {((tr.ret > 0).mean() * 100):3.0f}% | avg {tr.ret.mean() * 100:+5.1f}% | reach +20% {((tr.mfe >= .2).mean() * 100):3.0f}% | SPY next 4 wks {x.spy_next4.mean() * 100:+4.1f}%")
    print("\n".join(out))
print(f"lid {need}+ touches, {len(W)} weeks {W.index[0].date()} -> {W.index[-1].date()}")
tab("count4"); tab("holding")
print("\ncorrelations (weekly): count4 vs win of that week's breakouts", round(W[["count4", "win_new"]].corr().iloc[0, 1], 2),
      "| holding vs win", round(W[["holding", "win_new"]].corr().iloc[0, 1], 2), "| holding vs SPY next 4", round(W[["holding", "spy_next4"]].corr().iloc[0, 1], 2),
      "| count4 vs SPY next 4", round(W[["count4", "spy_next4"]].corr().iloc[0, 1], 2))
print("\nlast 12 weeks:"); print(W.tail(12)[["count", "count4", "holding", "win_new"]].round(2).to_string())
W.to_csv(f"tools/lid_study/climate_{need}.csv")
