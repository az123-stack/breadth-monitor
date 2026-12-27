"""Ticker list for the study: every 1-4 letter symbol Alpaca has bars for (brute.py), minus live funds, warrants, units,
preferreds and SPAC shells. Live names come from the NASDAQ/NYSE/AMEX lists in data/*.json; symbols that stopped trading before
2026 are kept as 'dead' (funds among them are removed later in build.py by their correlation to sector funds)."""
import json, pickle, re, sys
sys.path.insert(0, '/home/user/breadth-monitor')
from breadth import store
BAD = re.compile(r'warrant|\bunits?\b|\brights?\b|preferred|notes? due|debenture|% |acquisition corp|blank check|\bfund\b|\btrust units|municipal|depositary shares? (each )?representing .*(preferred|interest)', re.I)
R = pickle.load(open('data/yearly.pkl', 'rb')); a = {}
for e in ('nasdaq', 'nyse', 'amex'):
    for x in json.load(open(f'data/{e}.json')): a[x['symbol'].strip()] = x
uni = store.load_universe()
live = {s for s, x in a.items() if x['industry'] != 'Blank Checks' and not BAD.search(x['name'])}
keep = []
for s, b in R.items():
    if max(v*vw for *_, v, vw in b)/252 < 1e6: continue
    k = 'live' if s in live else 'mon' if s in uni else 'dead' if max(x[0] for x in b) < '2026' and s not in a else None
    if k: keep.append((s, k, len(b)))
pickle.dump(keep, open('data/keep.pkl', 'wb'))
