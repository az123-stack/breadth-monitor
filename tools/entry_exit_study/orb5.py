"""5-minute bars for every (entry day, stock) in the 5 sessions after a leader signal -> opening-range fills."""
import os,pickle,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from daily import get
from bt import O,H,L,C,cal,last,screens,load
from ee import signals
st=pd.read_parquet('data/st.parquet');U="https://data.alpaca.markets/v2/stocks/bars?timeframe=5Min&start={a}&end={b}&adjustment=split&feed=sip&limit=10000&symbols="
def split(J):  # a run of days with a long gap inside would pull months of bars
    return [J] if J[-1][0]-J[0][0]<=10 else [[j] for j in J]
def job(J):
    """J: up to 5 consecutive (day, stocks); one request covers them all, then regular-session bars are saved per day."""
    J=[j for j in J if not os.path.exists(f'data/m5/{j[0]}.parquet')]
    if not J: return
    op={cal[k].strftime('%Y-%m-%d'):(k,set(ss),(cal[k].tz_localize('America/New_York')+pd.Timedelta(hours=9,minutes=30)).tz_convert('UTC').strftime('%H:%M')) for k,ss in J}
    z=lambda k,m:(cal[k].tz_localize('America/New_York')+pd.Timedelta(minutes=m)).tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')
    nm={st.t[s]:s for _,ss in J for s in ss};N=list(nm);rows={k:[] for k,_ in J}
    for i in range(0,len(N),100):
        tok=None
        while 1:
            x=get(U.format(a=z(J[0][0],570),b=z(J[-1][0],955))+','.join(N[i:i+100])+(f'&page_token={tok}' if tok else ''))
            for t,b in (x['bars'] or {}).items():
                s=nm[t]
                for y in b:
                    o=op.get(y['t'][:10]);hm=y['t'][11:16]
                    if o and s in o[1] and o[2]<=hm<f"{int(o[2][:2])+7}:00": rows[o[0]].append((s,hm,y['o'],y['h'],y['l'],y['c'],y['v']))
            tok=x.get('next_page_token')
            if not tok: break
    for k,r in rows.items():
        f=f'data/m5/{k}.parquet';pd.DataFrame(r,columns='s t o h l c v'.split()).to_parquet(f+'.tmp');os.rename(f+'.tmp',f)
if __name__=='__main__':
    os.makedirs('data/m5',exist_ok=True);need={}
    for a,b in(('2016-04-01','2022-10-31'),('2023-01-03','2026-12-24')):
        Q=load(a,b);S=screens(Q)
        g=signals(Q,S['leader']&(Q.spy200>0));print(a,len(g),flush=True)
        for p,s in zip(g.p,g.s):
            for k in range(p+1,min(p+6,last[s]+1,len(cal))): need.setdefault(k,set()).add(s)
    J=[(k,sorted(v)) for k,v in sorted(need.items())];print(len(J),sum(len(v) for _,v in J),flush=True)
    with ThreadPoolExecutor(8) as ex: list(ex.map(job,[g for i in range(0,len(J),5) for g in split(J[i:i+5])]))
    print('DONE')
