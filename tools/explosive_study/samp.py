import pickle,pandas as pd,subprocess,time
from daily import get
from concurrent.futures import ThreadPoolExecutor
K=sorted(k[0] for k in pickle.load(open('data/keep.pkl','rb')))
cal=pd.read_parquet('data/etf/0000000.parquet').query("t=='SPY'").date.sort_values()
D=[d.strftime('%Y-%m-%d') for d in cal[::10]]
B="https://data.alpaca.markets/v2/stocks/bars?timeframe=1Day&start={d}&end={d}&adjustment=raw&feed=sip&limit=10000&symbols="
def job(a):
    d,ch=a;out=[];tok=None
    while 1:
        x=get(B.format(d=d)+','.join(ch)+(f'&page_token={tok}' if tok else ''))
        out+=[(s,d,b[0]['c']) for s,b in (x['bars'] or {}).items()]
        tok=x.get('next_page_token')
        if not tok: return out
J=[(d,K[i:i+4500]) for d in D for i in range(0,len(K),4500)]
R=[]
with ThreadPoolExecutor(8) as ex:
    for o in ex.map(job,J): R+=o
pd.DataFrame(R,columns=['t','date','rc']).to_parquet('data/rawsamp.parquet');print(len(J),len(R))
