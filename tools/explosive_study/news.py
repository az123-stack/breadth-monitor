import pandas as pd,numpy as np,pickle,json
from daily import get
from concurrent.futures import ThreadPoolExecutor
drop=pickle.load(open('data/drop.pkl','rb'));cal=pickle.load(open('data/mat.pkl','rb'))['cal']
e=pd.read_parquet('data/events.parquet');e=e[(e.price>=5)&(e.dv>=20)&~e.s.isin(drop)&(e.launch>='2026-07-01')]
rng=np.random.default_rng(0);J=[]
for r in e.itertuples():
    b=r.L+int(r.jbest);J.append((r.grp,'move',r.t,b,r.bestday,r.gapbest))
    q=r.L-int(rng.integers(10,31));J.append((r.grp,'control',r.t,q,np.nan,np.nan))
print(len(J),flush=True)
def job(j):
    a=(cal[j[3]-1]+pd.Timedelta(hours=21)).strftime('%Y-%m-%dT%H:%M:%SZ');b=(cal[j[3]]+pd.Timedelta(hours=21)).strftime('%Y-%m-%dT%H:%M:%SZ')
    d=get(f'https://data.alpaca.markets/v1beta1/news?symbols={j[2]}&start={a}&end={b}&limit=50&include_content=false')['news'] or []
    return [(x['headline'],(x.get('summary') or '')[:300],len(x['symbols'])) for x in d]
with ThreadPoolExecutor(6) as ex: R=list(ex.map(job,J))
D=pd.DataFrame(J,columns='grp kind t p bestday gapbest'.split());D['news']=[json.dumps(x) for x in R];D.to_parquet('data/news.parquet');print('DONE',(D.news!='[]').groupby([D.grp,D.kind]).mean())
