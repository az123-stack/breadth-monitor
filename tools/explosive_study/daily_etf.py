import itertools,string,subprocess,json,time,os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
U=string.ascii_uppercase
S=[''.join(x) for n in (1,2,3,4) for x in itertools.product(U,repeat=n)]
B="https://data.alpaca.markets/v2/stocks/bars?timeframe=1Day&start=2016-01-01&end=2026-12-24&adjustment=split&feed=sip&limit=10000&symbols="
def get(u):
    for k in range(60):
        r=subprocess.run(['curl','-s','--compressed','-m','90','-w','\n%{http_code}','-H','APCA-API-KEY-ID:PKDUMMY','-H','APCA-API-SECRET-KEY:d',u],capture_output=True,text=True).stdout
        b,c=r.rsplit('\n',1)
        if c=='200':
            try: return json.loads(b)
            except ValueError: pass
        time.sleep(2 if c=='429' else 4)
    raise RuntimeError(c+b[:200])
def job(a):
    i,ch=a;f=f'data/etf/{i:07d}.parquet'
    if os.path.exists(f): return
    rows=[];tok=None
    while 1:
        d=get(B+','.join(ch)+(f'&page_token={tok}' if tok else ''))
        for s,b in (d['bars'] or {}).items(): rows+=[(s,x['t'][:10],x['o'],x['h'],x['l'],x['c'],x['v'],x['vw']) for x in b]
        tok=d.get('next_page_token')
        if not tok: break
    df=pd.DataFrame(rows,columns=['t','date','o','h','l','c','v','vw']);df['date']=pd.to_datetime(df.date)
    df.to_parquet(f+'.tmp');os.rename(f+'.tmp',f);print(i,len(df),flush=True)
if __name__=='__main__':
    import pickle;K='SPY QQQ IWM RSP VXX XBI SMH GDX GDXJ USO UNG TLT EEM FXI XLE XLF XLK XLV XLI XLU XLB XLP XLY IYR KRE XOP OIH GLD SLV EWZ KWEB ASHR INDA EWJ HYG LQD IBB TAN URA LIT ARKK JETS DBA UUP VGK EWY EWW EWG SOXX COPX PALL CORN WEAT IEF AMLP GBTC MJ'.split();C=[(i,K[i:i+100]) for i in range(0,len(K),100)]
    with ThreadPoolExecutor(8) as ex: list(ex.map(job,C))
    print('DONE')
