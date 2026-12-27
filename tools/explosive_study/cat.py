"""Catalogue of moves: non-overlapping episodes, launch = lowest close before the hit."""
import pickle,numpy as np,pandas as pd
M=pickle.load(open('data/mat.pkl','rb'));c=M['c'].ffill(limit=3);C=c.values;o=M['o'].values;rc=M['rc'].values;v=M['v']
dv=(v*M['c']).rolling(20,min_periods=15).mean().values/1e6
adr=(M['h']/M['l']-1).rolling(20,min_periods=15).mean().values*100
v50=v.rolling(50,min_periods=20).mean().shift(1).values;V=v.values
cal=M['cal'];st=pd.read_parquet('data/st.parquet');n=len(cal);out=[]
def run(X,H,g):
    fm=c[::-1].rolling(H,min_periods=1).max()[::-1].shift(-1).values
    Q=fm/C-1>=X
    for s in np.where(Q.any(0))[0]:
        q=np.where(Q[:,s])[0];x=C[:,s];nxt=-1
        for t in q:
            if t<nxt: continue
            w=x[t+1:t+H+1];hit=t+1+int(np.argmax(w>=x[t]*(1+X)))
            L=t+int(np.nanargmin(x[t:hit]));w=x[L+1:L+H+1];pk=L+1+int(np.nanargmax(w));h=L+1+int(np.argmax(w>=x[L]*(1+X)))
            nxt=pk
            d=np.arange(L+1,h+1);g1=o[d,s]/x[d-1]-1;m=x[d]/x[d-1]-1;j=int(np.nanargmax(m)) if np.isfinite(m).any() else 0
            out.append((g,s,L,h,pk,x[pk]/x[L]-1,rc[L,s],dv[L,s],adr[L,s],dv[min(h,n-1),s],m[j],g1[j],V[d[j],s]/v50[d[j],s],np.nansum(np.log1p(g1)),np.log(x[h]/x[L]),j+1))
run(.2,5,'fast');run(.5,42,'big')
E_=pd.DataFrame(out,columns='grp s L hit pk gain price dv adr dvhit bestday gapbest rvbest gapsum logmove jbest'.split())
E_['t']=st.t.values[E_.s];E_['launch']=cal[E_.L];E_['hitdate']=cal[E_.hit];E_['peak']=cal[E_.pk];E_['days']=E_.hit-E_.L
E_.to_parquet('data/events.parquet')
for nm,u in(('$3+/$5M',E_[(E_.price>=3)&(E_.dv>=5)]),('$5+/$20M',E_[(E_.price>=5)&(E_.dv>=20)])):
    print(nm);print(u.groupby('grp').agg(n=('s','size'),stocks=('t','nunique'),gain=('gain','median'),days=('days','median'),adr=('adr','median'),best=('bestday','median'),gapb=('gapbest','median'),rvb=('rvbest','median')).round(3));print(u.groupby([u.launch.dt.year,'grp']).size().unstack())
