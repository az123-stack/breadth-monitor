"""Factors and combined setups fixed from 2016-04..2022-10 only, then run once on 2023-01 onward."""
import pandas as pd,numpy as np
from fac import prep,stat
pd.set_option('display.width',250)
st=pd.read_parquet('data/st.parquet');sub=pd.read_csv('/home/user/breadth-monitor/data/subthemes.csv').set_index('ticker').subtheme
def get(a,b,f='data/Q.parquet'):
    Q=prep(pd.read_parquet(f).query(f"date>='{a}' and date<='{b}'"))
    Q['sub']=Q.s.map(st.t).map(sub);g=Q[Q['sub'].notna()].groupby(['p','sub']).r63.agg(['median','size']).reset_index();g=g[g['size']>=4];g['subrk']=g.groupby('p')['median'].rank(pct=True)
    return Q.merge(g[['p','sub','subrk']],on=['p','sub'],how='left')
def conds(q):
    W=(q.t2108<=20)|(q.spy_dd<=-.15)
    notx=(q.ma50<=.5)&(q.r21<=.5)&(q.rv1<2)&(q.age>=252)
    lead=(q.rs>=80)&(q.offhi>=-.2)&(q.ma200>=.3)&notx
    return {'all ADR 5%+':q.adr>0,
    '+ RS 80+':q.rs>=80,'+ within 20% of 52w high':q.offhi>=-.2,'+ 30-80% above 200d':q.ma200.between(.3,.8),'+ doubled+ off 52w low':q.offlo>=1,
    '+ sub-theme top third':q.subrk>=.67,'+ sub-theme bottom third':q.subrk<=.33,'+ 4+ past 20% pops in yr':q.n20_252>=4,
    '- 50%+ above 50d':q.ma50>.5,'- up 50%+ in a month':q.r21>.5,'- 4x volume today':q.rv1>=4,'- listed < 6 months':q.age<126,'- 50%+ below 52w high':q.offhi<-.5,'- 8% gap on 3x vol, 10 days':q.ep10==1,
    'mkt washout':W,'mkt normal':~W,'mkt SPY 15%+ off high':q.spy_dd<=-.15,'mkt breadth 20-50':q.t2108.between(20,50),
    'A LEADER':lead,'A LEADER, top sub-theme':lead&(q.subrk>=.67),
    'B WASHOUT REBOUND':W&(q.r21<=-.2),'B but mkt normal':~W&(q.r21<=-.2)}
if __name__=='__main__':
    cols=['n','hit5','bad5','hit5_V','t5','hit42','bad42','hit42_V','bad42_V','t42','e5','te5','e42','te42']
    for nm,a,b in(('DISCOVERY','2016-04-01','2022-10-31'),('VALIDATION','2023-01-03','2026-12-24')):
        Q=get(a,b);print(nm);top=Q.adr>=5
        print('ADR5+: share of days %.3f, of fast hits %.3f, of big hits %.3f | rates below5: %.4f %.4f'%(top.mean(),Q.hit5[top].sum()/Q.hit5.sum(),Q.hit42[top].sum()/Q.hit42.sum(),Q.hit5[~top].mean(),Q.hit42[~top].mean()))
        H=Q[top].copy();C=conds(H);D=pd.DataFrame({k:stat(H,m) for k,m in C.items()}).T;D['h42med']=[H.h42[m].median()*100 for m in C.values()];D['h42avg']=[H.h42[m].mean()*100 for m in C.values()];D['names/day']=[m.sum()/H.p.nunique() for m in C.values()]
        print(D[cols+['h42avg','h42med','names/day']].round(2).to_string());D.to_parquet(f'data/lock_{nm}.parquet')
