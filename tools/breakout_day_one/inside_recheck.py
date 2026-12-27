# independent recompute straight from the bars, stock by stock, no shared code
import pickle,numpy as np,pandas as pd
M=pickle.load(open('d/mat.pkl','rb'));dr=set(pickle.load(open('d/drop.pkl','rb')));cal=M['cal'];n=M['c'].shape[1];out=[]
for s in range(0,n):
    if s in dr: continue
    d=pd.DataFrame({k:M[k].iloc[:,s].values.astype(float) for k in('o','h','l','c','v','rc')}).dropna(subset=['c'])
    if len(d)<80: continue
    a=(d.h/d.l-1).rolling(20).mean();sp=d.h.rolling(5).max()/d.l.rolling(5).min()-1;dv=((d.h+d.l+d.c)/3*d.v).rolling(20).mean()
    ok=(d.rc>=5)&(dv>=2e7)&(np.arange(len(d))>=60);f=d.c.shift(-5)/d.c-1;r=d.c.pct_change()
    u=pd.concat([r.shift(-j)>=.04 for j in range(1,6)],axis=1).values;w=pd.concat([r.shift(-j)<=-.04 for j in range(1,6)],axis=1).values
    fu=np.where(u.any(1),u.argmax(1),9);fd=np.where(w.any(1),w.argmax(1),9)
    x=pd.DataFrame({'p':d.index,'a':a*100,'t':sp/a<=1.5,'f':f,'u':fu<fd,'w':fd<fu,'s':s})[(ok&f.notna()&a.notna()).values];out.append(x)
X=pd.concat(out);X['per']=np.where(cal[X.p]<'2022-11-01','A',np.where(cal[X.p]>='2023-01-01','B','-'))
X['b']=pd.cut(X.a,[0,2,3,4,5,6,8,10,15,999],right=False);X['f']=X.f.clip(-1,3)
g=X[~X.t].groupby(['p','b'],observed=True).f.agg(['mean','size']);T=X[X.t].join(g,on=['p','b']);T=T[T['size']>=5]
for a in'AB':
    q=T[T.per==a];print(a,len(q),'mean %.2f up %.1f down %.1f vs similar by day %.2f'%(q.f.mean()*100,q.u.mean()*100,q.w.mean()*100,(q.f-q['mean']).groupby(q.p).mean().mean()*100))
