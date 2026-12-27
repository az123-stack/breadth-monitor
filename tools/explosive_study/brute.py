import itertools,string,subprocess,json,time,pickle
from concurrent.futures import ThreadPoolExecutor
U=string.ascii_uppercase
S=[''.join(x) for n in (1,2,3,4) for x in itertools.product(U,repeat=n)]
B="https://data.alpaca.markets/v2/stocks/bars?timeframe=12Month&start=2016-01-01&end=2026-12-24&adjustment=split&feed=sip&limit=10000&symbols="
def get(u):
    for k in range(8):
        r=subprocess.run(['curl','-s','-m','90','-w','\n%{http_code}','-H','APCA-API-KEY-ID:PKDUMMY','-H','APCA-API-SECRET-KEY:d',u],capture_output=True,text=True).stdout
        b,c=r.rsplit('\n',1)
        if c=='200': return json.loads(b)
        time.sleep(3*(k+1))
    raise RuntimeError(c+b[:200])
def job(ch):
    out={};tok=None
    while 1:
        d=get(B+','.join(ch)+(f'&page_token={tok}' if tok else ''))
        for s,b in (d['bars'] or {}).items(): out.setdefault(s,[]).extend((x['t'][:4],x['o'],x['h'],x['l'],x['c'],x['v'],x['vw']) for x in b)
        tok=d.get('next_page_token')
        if not tok: return out
if __name__=='__main__':
    R={}
    with ThreadPoolExecutor(3) as ex:
        for o in ex.map(job,[S[i:i+5000] for i in range(0,len(S),5000)]): R.update(o)
    pickle.dump(R,open('data/yearly.pkl','wb')); print(len(R))
