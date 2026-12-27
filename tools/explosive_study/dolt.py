import subprocess,json,time,sys,string
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
D='https://www.dolthub.com/api/v1alpha1/post-no-preference/earnings/master'
def q(s):
    for k in range(6):
        o=subprocess.run(['curl','-sG','-m','60',D,'--data-urlencode','q='+s],capture_output=True,text=True).stdout
        try:
            d=json.loads(o)
            if d['query_execution_status'] in('Success','RowLimit'): return d['rows']
            print(d['query_execution_message'][:100],flush=True)
        except ValueError: pass
        time.sleep(3*(k+1))
    raise RuntimeError(s)
def walk(a):
    tab,dc,lo,hi=a;out=[];key=(lo,'1900-01-01')
    while 1:
        r=q(f"select * from {tab} where act_symbol>='{key[0]}' and (act_symbol>'{key[0]}' or {dc}>'{key[1]}') and act_symbol<'{hi}' order by act_symbol,{dc} limit 1000")
        out+=r
        if not r or len(r)<200: return out
        key=(r[-1]['act_symbol'],r[-1][dc])
if __name__=='__main__':
    t=time.time();r=q("select * from eps_history order by act_symbol,period_end_date limit 5000");print('page',len(r),time.time()-t)
    U=string.ascii_uppercase;C=[]
    for a in U:
        b=[a]+[a+x for x in 'EIMQU'];
        for i,x in enumerate(b): C.append((x,b[i+1] if i+1<len(b) else chr(ord(a)+1)))
    for tab,dc,f in(('eps_history','period_end_date','hist'),('earnings_calendar','date','cal')):
        with ThreadPoolExecutor(5) as ex: R=[y for x in ex.map(walk,[(tab,dc,l,h) for l,h in C]) for y in x]
        d=pd.DataFrame(R).drop_duplicates();d.to_parquet(f+'.parquet');print(tab,d.shape,time.time()-t,flush=True)
    print('DONE')
