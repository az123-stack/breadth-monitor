import pandas as pd,numpy as np
from fac import prep,stat
pd.set_option('display.width',250)
Q=pd.read_parquet('data/Q.parquet').query("date<='2022-10-31' and date>='2016-04-01'")
st=pd.read_parquet('data/st.parquet');sub=pd.read_csv('/home/user/breadth-monitor/data/subthemes.csv').set_index('ticker').subtheme
Q['sub']=Q.s.map(st.t).map(sub)
Q=prep(Q)
g=Q[Q['sub'].notna()].groupby(['p','sub']).r63.agg(['median','size']).reset_index();g=g[g['size']>=4];g['subrk']=g.groupby('p')['median'].rank(pct=True)
Q=Q.merge(g[['p','sub','subrk']],on=['p','sub'],how='left')
cols=['share','hit5','bad5','hit42','bad42','e42','te42','e5','te5']
def show(q,conds):
    D=pd.DataFrame({k:stat(q,m) for k,m in conds.items()}).T;D['ud5']=D.hit5/D.bad5;D['ud42']=D.hit42/D.bad42;print(D[['n']+cols[1:]+['ud5','ud42']].round(2).to_string())
def bk(q,c,e): 
    x=pd.cut(q[c],e);return {f'{c} {i}':x==i for i in x.cat.categories}
print('ADR buckets');show(Q,bk(Q,'adr',[0,2,3,4,5,6,8,10,100]))
tot5=Q.hit5.sum();tot42=Q.hit42.sum()
for a in(4,5,6): print(a,(Q.adr>=a).mean().round(3),Q.hit5[Q.adr>=a].sum()/tot5,Q.hit42[Q.adr>=a].sum()/tot42)
H=Q[Q.adr>=5].copy()
print('within ADR>=5: market');c={}
for f,e in dict(t2108=[0,20,35,50,65,101],spy_dd=[-1,-.15,-.08,-.03,0.1],spy200=[-1,0,.05,1],ratio10=[0,.6,.9,1.2,1.8,99],spyvol=[0,10,15,20,30,200],n20=[-1,.3,.7,1.5,4,99]).items(): c|=bk(H,f,e)
show(H,c)
c={'all':H.adr>0}
for f,e in dict(rs=[0,20,50,80,90,95,100],r252=[-1,-.5,-.2,.2,.6,1.5,99],offlo=[-.1,.25,.5,1,2,4,999],offhi=[-1,-.7,-.5,-.35,-.2,-.1,.01],ma50=[-1,-.2,-.05,.05,.2,.5,99],ma200=[-1,-.3,0,.3,.8,99],r21=[-1,-.2,0,.2,.5,99],n20_252=[-1,0,1,3,6,99],adr5_60=[0,.6,.75,.9,1.1,1.5,99],rv1=[0,.5,.8,1.2,2,4,999],price=[5,10,20,50,100,9999],dv=[20,40,100,300,1e6],age=[0,126,252,504,9998,99999],subrk=[0,.33,.67,.9,1],ep63=[-1,.5,1],peer5=[-1,0,.05,.1,1]).items(): c|=bk(H,f,e)
show(H,c)
