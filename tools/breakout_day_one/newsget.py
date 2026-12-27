import four;from four import *
import json,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
st=pd.read_parquet('d/st.parquet');W=S['4%+ on higher volume']&wide;q0=int(np.searchsorted(cal,pd.Timestamp('2026-05-01')))
J=[]
p,s=np.where((W&v15));k=p>=q0
J+=[(a,b,'brk') for a,b in zip(p[k],s[k])]
p,s=np.where(W&tt);k=p>=q0;J+=[(a,b,'brk') for a,b in zip(p[k],s[k])]
X=pd.read_parquet('d/moves1.parquet');k=X.L>=q0-1;J+=[(a+1,b,'day1') for a,b in zip(X.L[k],X.s[k])]
g=np.random.default_rng(0);n0=len(J)
for a,b,_ in J[:]: 
    for _ in range(20):
        z=int(g.integers(q0,T-6))
        if CTL[z,b] and abs(z-a)>5: J.append((z,b,'ctl'));break
J=pd.DataFrame(J,columns=['p','s','k']);J['t']=st.t.values[J.s];print(J.k.value_counts().to_dict(),'days',J.p.nunique())
def get(u):
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'APCA-API-KEY-ID':'x','APCA-API-SECRET-KEY':'x'}),timeout=40))
        except Exception as e: err=e;time.sleep(4*(i+1))
    raise err
def day(a):
    p,ts=a;ts=set(ts);A=cal[p-1].strftime('%Y-%m-%d')+'T16:00:00-05:00';B=cal[p].strftime('%Y-%m-%d')+'T16:00:00-05:00'
    if cal[p]<pd.Timestamp('2026-11-01'): B=B.replace('-05:00','-04:00')
    if cal[p-1]<pd.Timestamp('2026-11-01'): A=A.replace('-05:00','-04:00')
    out=[];L_=sorted(ts)
    for i in range(0,len(L_),40):
        tok=''
        while 1:
            d=get('https://data.alpaca.markets/v1beta1/news?'+urllib.parse.urlencode(dict(symbols=','.join(L_[i:i+40]),start=A,end=B,limit=50,include_content='false',**({'page_token':tok} if tok else {}))))
            for x in d['news'] or []:
                for y in ts&set(x['symbols']): out.append((p,y,x['headline'],(x.get('summary')or'')[:200],len(x['symbols']),x['created_at'],x['source']))
            tok=d.get('next_page_token')
            if not tok: break
    return out
with ThreadPoolExecutor(5) as ex: Rr=[z for x in ex.map(day,[(p,g.t.unique()) for p,g in J.groupby('p')]) for z in x]
Nw=pd.DataFrame(Rr,columns='p t head summ nsym at src'.split()).drop_duplicates(['p','t','head']);Nw.to_parquet('d/newsraw.parquet');J.to_parquet('d/newsjobs.parquet')
print(len(Nw),Nw.src.value_counts().to_dict());print(Nw.groupby(cal[Nw.p].month).size().to_dict());print(Nw.sample(40,random_state=1)[['t','nsym','head']].to_string())
