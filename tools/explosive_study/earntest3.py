"""Does the last surprise sort the leader screen's trades? Same locked rule. Plus a separate recompute of the post-beat drift."""
import pandas as pd,numpy as np
from gate import *
m=pd.read_parquet('data/earn_match.parquet');print(m[(m.t.isin(['NVDA','SMCI','META']))&(m.rd.between('2024-01-01','2024-08-30'))][['t','rd','pe','est','rep','when']].to_string())
m=m[m.amc|m.bmo];raw=pd.read_parquet('data/Q.parquet',columns=['p','s','price','adr','date','h42']);m=m.drop(columns=['price'],errors='ignore').merge(raw[['p','s','price']],on=['p','s']);m['sur']=(m.rep-m.est)/m.price
m['fifth']=m.groupby(m.rd.dt.to_period('Q')).sur.rank(pct=True);L=m[['p','s','fifth']].sort_values('p').astype({'p':'int64','s':'int64'})
for a,b in(('2020-06-01','2022-10-31'),('2023-01-03','2026-12-24')):
    Q=load(a,b);S=screens(Q);g=gates(Q)['SPY>200d']
    for nm in('leader+subtheme','leader+peers'):
        T=trades(Q,S[nm]&g,(0,2.,2)).astype({'p':'int64','s':'int64'}).sort_values('p');T=pd.merge_asof(T,L,on='p',by='s',tolerance=63)
        for lab,x in(('big beat',T.fifth>.8),('other report',T.fifth<=.8),('none known',T.fifth.isna())): z=summ(T[x]);print(a[:4],nm,lab,{k:round(float(z[k]),2) for k in('n','avg','med','win','R','vsSPY','t')})
# plain recompute: 42-session return, stock-days within 42 sessions of a top-fifth surprise, minus same-day stocks with ADR within 1 point
r=raw[(raw.adr>=5)].sort_values('p').astype({'p':'int64','s':'int64'});r=pd.merge_asof(r,L.rename(columns={'p':'q'}).assign(p=lambda d:d.q),on='p',by='s',tolerance=42,allow_exact_matches=False);r['b']=r.adr.clip(upper=15).astype(int);r['x']=r.h42.clip(-1,1.5);r['e']=r.x-r.groupby(['p','b']).x.transform('mean')
for a,b in(('2020-04-01','2022-10-31'),('2023-01-03','2026-12-24')):
    y=r[(r.date>=a)&(r.date<=b)&(r.fifth>.8)];w=y.groupby(y.date.dt.to_period('M')).e.mean();print('recompute',a[:4],len(y),round(y.e.mean()*100,2),'t',round(w.mean()/w.std()*len(w)**.5,2))
