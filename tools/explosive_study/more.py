import pandas as pd,numpy as np,pickle,sys
from lock import get
from fac import stat
which=sys.argv[1]
if which=='ev':
    drop=pickle.load(open('data/drop.pkl','rb'));e=pd.read_parquet('data/events.parquet');e=e[(e.price>=5)&(e.dv>=20)&~e.s.isin(drop)]
    f=e[e.grp=='fast'];b=e[e.grp=='big'];print(len(f),f.t.nunique(),len(b),b.t.nunique())
    # overlap on calendar: fast window (L..hit) inside big window (L..pk) of same stock
    fs={};[fs.setdefault(r.s,[]).append((r.L,r.hit)) for r in f.itertuples()];bs={};[bs.setdefault(r.s,[]).append((r.L,r.pk)) for r in b.itertuples()]
    inb=[any(L>=a-1 and h<=z+1 for a,z in bs.get(s,[])) for s,L,h in zip(f.s,f.L,f.hit)]
    hasf=[any(L>=a-1 and h<=z+1 for L,h in fs.get(s,[])) for s,a,z in zip(b.s,b.L,b.pk)]
    first=[min([L-a for L,h in fs.get(s,[]) if L>=a-1 and h<=z+1],default=np.nan) for s,a,z in zip(b.s,b.L,b.pk)]
    print('fast inside a big move',np.mean(inb),'big containing a fast burst',np.mean(hasf),'days from big launch to its first burst: quartiles',np.nanpercentile(first,[25,50,75]),'burst at launch(<=2d) of all big',np.mean(np.array(first)<=2))
    for g,x in(('fast',f),('big',b)):
        sh=np.log1p(x.bestday)/x.logmove
        print(g,'gain med',x.gain.median(),'days',x.days.median(),'share of move from best day med',sh.median(),'one-day movers(best day>=80%)',(sh>=.8).mean(),'best day gap>=8%',(x.gapbest>=.08).mean(),'& >=3x vol',((x.gapbest>=.08)&(x.rvbest>=3)).mean(),'best-day vol>=2x',(x.rvbest>=2).mean(),'overnight share',(x.gapsum/x.logmove).median(),'reach 100%',(x.gain>=1).mean())
        print('  price<10 %.2f 10-50 %.2f >50 %.2f'%((x.price<10).mean(),x.price.between(10,50).mean(),(x.price>50).mean()),'repeat: top 10%% of stocks have %.2f of events'%(x.t.value_counts().sort_values(ascending=False).iloc[:x.t.nunique()//10].sum()/len(x)))
    m=b.launch.dt.to_period('M').value_counts();print('top months big',m.head(12).to_dict(),'share in top 12 months',m.head(12).sum()/len(b))
if which=='wash':
    mk=pd.read_parquet('data/mk.parquet');mk['w']=(mk.t2108<=20)|(mk.spy_dd<=-.15);i=np.where(mk.w&(mk.date>='2016-04-01'))[0]
    P=pd.read_parquet('data/Q.parquet',columns=['p','adr','hit42','bad42','h42','hit5','r21']);P=P[P.adr>=5]
    s=i[0];pr=i[0];E=[]
    for k in list(i[1:])+[10**6]:
        if k-pr>42: E.append((s,pr));s=k
        pr=k
    for a,z in E:
        q=P[P.p.isin(i[(i>=a)&(i<=z)])];w=q[q.r21<=-.2];print(mk.date[a].date(),mk.date[z].date(),'days',((i>=a)&(i<=z)).sum(),'all ADR5: hit42 %.1f bad %.1f avg %.1f hit5 %.1f'%(q.hit42.mean()*100,q.bad42.mean()*100,q.h42.mean()*100,q.hit5.mean()*100),'| down 20%%: %.1f %.1f %.1f n%d'%(w.hit42.mean()*100,w.bad42.mean()*100,w.h42.mean()*100,len(w)))
if which=='peer':
    M=pickle.load(open('data/mat.pkl','rb'));c=M['c'];r=np.log(c).diff().clip(-.3,.3).values
    Q=pd.read_parquet('data/Q.parquet',columns=['p','s','r63','adr','hit5','bad5','hit42','bad42','h5','h42','date']);out=[]
    ps=np.sort(Q.p.unique());ps=ps[ps>=140];Q=Q.set_index('p')
    for a in range(ps[0],ps[-1],10):
        if a not in Q.index: continue
        q=Q.loc[a];s=q.s.values;X=r[a-119:a+1][:,s];ok=np.isfinite(X).sum(0)>=100;s=s[ok];X=np.nan_to_num(X[:,ok]);mkt=X.mean(1,keepdims=True)
        X=X-X.mean(0);mm=mkt-mkt.mean();X=X-mm*((X*mm).sum(0)/(mm**2).sum());X/=np.sqrt((X**2).sum(0))+1e-9
        K=X.T@X;np.fill_diagonal(K,-9);nb=np.argpartition(-K,10,1)[:,:10];r63=pd.Series(q.r63.values,index=q.s.values).reindex(s).values
        pr=np.nanmedian(r63[nb],1);sim=np.take_along_axis(K,nb,1).mean(1)
        out.append(pd.DataFrame({'p':a,'s':s,'peer63':pr,'sim':sim}))
    N=pd.concat(out);N['prk']=N.groupby('p').peer63.rank(pct=True);N.to_parquet('data/peer.parquet')
    for nm,a,b in(('DISC','2016-04-01','2022-10-31'),('VAL','2023-01-03','2026-12-24')):
        q=get(a,b).merge(N,on=['p','s']);H=q[q.adr>=5]
        tight=H.sim>=H.sim.median();Cn={'all':H.p>0}
        for lo,hi in((0,.2),(.2,.4),(.4,.6),(.6,.8),(.8,.95),(.95,1)): Cn[f'peers {lo}-{hi}']=(H.prk>lo)&(H.prk<=hi)
        Cn['tight peers top fifth']=tight&(H.prk>.8);Cn['tight bottom fifth']=tight&(H.prk<=.2);Cn['peers top fifth, own rs<80']=(H.prk>.8)&(H.rs<80);Cn['peers bottom half, own rs>=80']=(H.prk<=.5)&(H.rs>=80);Cn['peers top fifth & rs>=80']=(H.prk>.8)&(H.rs>=80)
        print(nm);print(pd.DataFrame({k:stat(H,m) for k,m in Cn.items()}).T[['n','hit5','bad5','hit42','bad42','hit42_V','bad42_V','e42','te42']].round(2).to_string())
if which=='gbm':
    from sklearn.ensemble import HistGradientBoostingClassifier as G
    from fac import F
    F=[f for f in F if f not in('peer5','peer21','peerm')]
    cols=F+['spy50','spy200','spy_dd','spyvol','t2108','ratio10','n20'];keep=['p','s','date','hit5','hit42','bad42','bad5']
    Q=pd.read_parquet('data/Q.parquet',columns=list(dict.fromkeys(cols+keep)));tr=Q[(Q.date<='2022-10-31')&(Q.date>='2016-04-01')];va=Q[Q.date>='2023-01-03']
    for y in('hit5','hit42'):
        a=tr[tr[y].notna()].sample(1200000,random_state=0);v=va[va[y].notna()].copy()
        for nm,C in(('ADR only',['adr']),('ADR+price+past pops',['adr','price','n20_252']),('stock factors',F),('stock+market',cols)):
            m=G(max_iter=150,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=2000,l2_regularization=5).fit(a[C],a[y]);v['z']=m.predict_proba(v[C])[:,1]
            rk=v.groupby('p').z.rank(ascending=False);t=v[rk<=20];z=(v.z-v.groupby('p').z.transform('mean'));print(y,nm,'base %.2f top20/day hit %.1f bad %.1f'%(v[y].mean()*100,t[y].mean()*100,t['bad'+y[3:]].mean()*100),flush=True)
