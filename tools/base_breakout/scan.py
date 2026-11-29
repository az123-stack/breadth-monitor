"""Big-base breakout scan (Nov 27, 2026; Adam's Unity weekly chart). Nov 28 fix (Adam's LFST + DIS charts: "teach you to draw the box
better ... a little late"): the box top is where WEEKLY candle bodies cluster (basewatch.weekly_box, 90th percentile of body tops), not
the highest close, and every name gets a phase (basewatch.phase_of): 1 setting up · 2 breakout · 3 retest · 4 trend · failed.
Filters: $10+, $20M+/day, 150-day SMA rising, box at least 1.3x deep (top / base low), base 40+ weeks.
Tag 'dead leader' when the Yahoo all-time high (data/levels.json) is 1.5x+ the close."""
import sys, json, re, numpy as np, pandas as pd
sys.path.insert(0, ".")
from breadth import store, basewatch as BW
b = store.apply_splits(store.load_bars(), store.load_splits()); b["date"] = pd.to_datetime(b["date"]); b = b.drop_duplicates(["date", "ticker"])
lv = json.load(open("data/levels.json"))
try:
    s = open("docs/index.html").read(); D = json.loads(re.search(r'const DATA\s*=\s*(\{.*?\});\s*\n', s, re.S).group(1))
    meta = {x["t"]: x for x in D["themes"]["stocks"]}; subs = {x.get("theme"): x for x in D["themes"].get("subthemes", [])}
except Exception: meta, subs = {}, {}
out = []
for t, g in b.groupby("ticker"):
    g = g.sort_values("date")
    if len(g) < 300: continue
    c, v = g.c.to_numpy(float), g.v.to_numpy(float)
    if c[-1] < 10 or np.mean(c[-20:] * v[-20:]) < 20e6: continue
    s150 = pd.Series(c).rolling(150).mean().to_numpy()
    if not (s150[-1] > s150[-21]): continue
    bx = BW.weekly_box(g)
    if not bx: continue
    top, brk = bx["top"], bx["breakout"]
    base = g[g.date < brk] if brk is not None else g
    depth = top / base.c.min()
    if depth < 1.3: continue
    pos = c[-1] / top - 1
    wk = int((g.date.iloc[-1] - brk).days // 7) if brk is not None else None
    peak = float(g[g.date >= brk - pd.Timedelta(days=6)].c.max() / top - 1) if brk is not None else None
    rf = bx["last_fail"] is not None and (g.date.iloc[-1] - bx["last_fail"]).days <= 56
    ph = BW.phase_of(pos, wk, peak, rf)
    if ph in ("inside", "failed"): continue
    ath = (lv.get(t) or {}).get("ath"); mt = meta.get(t, {}); sb = subs.get(mt.get("sub"), {})
    out.append({"t": t, "phase": ph, "price": round(c[-1], 2), "top": top, "vs_top%": round(pos * 100, 1), "breakout": brk.date() if brk is not None else None,
                "weeks": wk, "try": bx["attempts"], "lid": bx["src"].startswith("lid"), "depth_x": round(depth, 2),
                "adr": round(float(((g.h / g.l - 1).tail(20).mean()) * 100), 1), "brk_vol_x": round(float(g.v.tail(5).mean() / g.v.tail(50).mean()), 2), "dead_leader": bool(ath and ath >= 1.5 * c[-1]), "rs": mt.get("rsr"), "rs4w": mt.get("rs4w"),
                "sub": mt.get("sub"), "sub_rank": sb.get("rank"), "vol_x": round(v[-5:].mean() / v[-50:].mean(), 2)})
df = pd.DataFrame(out)
order = {"setting_up": 0, "breakout": 1, "retest": 2, "trend": 3}
df = df.assign(o=df.phase.map(order)).sort_values(["o", "rs"], ascending=[True, False]).drop(columns="o")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print(f"{len(df)} names; data through {b.date.max().date()}"); print(df.phase.value_counts().to_dict())
print(df[df.phase != "trend"].to_string(index=False))
df.to_csv("tools/base_breakout/latest.csv", index=False)
