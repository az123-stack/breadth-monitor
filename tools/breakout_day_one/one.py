import pickle,numpy as np,pandas as pd,warnings,itertools;warnings.filterwarnings('ignore')
M=pickle.load(open('d/mat.pkl','rb'));drop=pickle.load(open('d/drop.pkl','rb'));cal=M['cal']
o,h,l,c,v,rc=(M[k].reset_index(drop=True).astype('float64') for k in('o','h','l','c','v','rc'))
C=c.values;O=o.values;H=h.values;L=l.values;V=v.values;T,N=C.shape
R=C/c.ffill(limit=3).shift(1).values-1
rng=h/l-1;adr=rng.rolling(20,min_periods=15).mean().values*100;RG=rng.values
rp=np.where(H>L,(C-L)/np.where(H>L,H-L,1),.5)
pm=rng.shift(1).rolling(3,min_periods=2).max().values
dv=(((h+l+c)/3*v)/1e6).rolling(20,min_periods=15).mean().values
volup=V>v.shift(1).values;wide=RG>pm;top=rp>=.7;b4=R>=.04
per=np.where(cal<'2022-11-01','A',np.where(cal>='2023-01-01','B','-'))
good=np.ones(N,bool);good[list(drop)]=False
a1=np.vstack([np.full((1,N),np.nan),adr[:-1]]);d1=np.vstack([np.full((1,N),np.nan),dv[:-1]]);p1=np.vstack([np.full((1,N),np.nan),rc.values[:-1]])
nob=(c.notna().cumsum()>60).values
EL=np.isfinite(R)&(p1>=5)&(d1>=20)&np.isfinite(a1)&nob&good
BI=[2,3,4,5,6,8,10,15];band=np.where(np.isfinite(a1),np.digitize(a1,BI),-1)
if __name__=='__main__':
    E=pd.read_parquet('d/events.parquet');E=E[(E.grp=='fast')&(E.price>=5)&(E.dv>=20)&~E.s.isin(drop)].reset_index(drop=True)
    base4=np.zeros((T and 9,));base={}
    for q in range(9):
        m=EL&(band==q);base[q]=[m.sum()]+[(x&m).sum()/m.sum() for x in(b4,b4&volup,b4&volup&wide&top,volup,wide,top)]
    print('ordinary day by ADR band [n,4%,4%+vol,4%+vol+wide+top,volup,wide,top]');[print(['<2']+BI and (['<2']+BI)[q],np.round(base[q],3)) for q in base]
    P=list(itertools.permutations(range(5)));lg=np.log(1.2);rows=[]
    for s,a,b in zip(E.s.values,E.L.values,E.hit.values):
        r=R[a+1:b+1,s]
        if not np.isfinite(r).all(): rows.append([np.nan]*12);continue
        n=len(r);f=r>=.04;x=np.log1p(r)
        ps=np.array(list(itertools.permutations(range(n))));cs=x[ps].cumsum(1)
        ok=(cs>=-1e-9).all(1)&((cs[:,:-1]<lg-1e-9).all(1) if n>1 else True)
        d=a+1;k=max(0,int(band[d,s]))
        rows.append([n,f[0],f.any(),int(np.argmax(f))+1 if f.any() else 9,f[ps[ok]][:,0].mean() if ok.any() else np.nan,f[0]&volup[d,s],volup[d,s],wide[d,s],top[d,s],f[0]&volup[d,s]&wide[d,s]&top[d,s],base[k][1],r[0]])
    X=pd.concat([E,pd.DataFrame(rows,columns='n d4 any4 pos rnd d4v vup wd tp full base r1'.split(),dtype='float64')],axis=1).dropna(subset=['n'])
    X['per']=per[X.L];X['big']=R[X.L+1,X.s]>=0
    pp=X[['L','s']].copy();ex=np.zeros(len(X),bool)
    # fresh: no 20% five-day gain in prior 60 sessions
    up5=(c/c.shift(5)-1>=.2).rolling(60,min_periods=1).max().values;X['fresh']=up5[X.L,X.s]==0
    cols='d4 rnd base any4 d4v vup wd tp full'.split()
    def show(nm,g): print(f'{nm:16}',len(g),(g[cols].mean()*100).round(1).to_dict(),'days',g.n.median(),'med day1 %.1f'%(g.r1.median()*100),'left after day1 med %.1f'%(((1+g.gain)/(1+g.r1)-1).median()*100))
    show('all',X);show('n>=2 days',X[X.n>=2])
    for k in range(1,6): show(f'{k}-day',X[X.n==k])
    for a in'AB': show(a,X[X.per==a])
    show('fresh',X[X.fresh]);show('repeat',X[~X.fresh])
    for lo,hi in((0,3),(3,5),(5,8),(8,99)): show(f'adr {lo}-{hi}',X[(X.adr>=lo)&(X.adr<hi)])
    print('position of first 4% day',X.pos.value_counts(normalize=True).round(3).to_dict())
    X.to_parquet('d/moves1.parquet')
    # def 2: fixed window
    up=(c/c.shift(5)-1>=.2);f=up&~(up.shift(1).rolling(20,min_periods=1).max().fillna(0)>0);p,s=np.where(f.values);k=(p>30);p,s=p[k],s[k];d=p-4;m=EL[d,s];p,s,d=p[m],s[m],d[m]
    W=np.stack([R[p-j,s] for j in(4,3,2,1,0)],1);g=np.isfinite(W).all(1);W=W[g];print('window def n',len(W),'share 4%+ on day 1..5',(W>=.04).mean(0).round(3),'any',(W>=.04).any(1).mean().round(3),'avg of 5',(W>=.04).mean().round(3))
