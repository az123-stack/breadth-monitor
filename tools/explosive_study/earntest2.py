import pandas as pd,numpy as np,pickle
from fac import prep,stat
pd.set_option('display.width',230)
m=pd.read_parquet('data/earn_match.parquet');Q=prep(pd.read_parquet('data/Q.parquet').query("date>='2020-04-01'"))
st=pd.read_parquet('data/st.parquet');sub=pd.read_csv('/home/user/breadth-monitor/data/subthemes.csv').set_index('ticker').subtheme
m['prevbeat']=m.sort_values('pe').groupby('t').apply(lambda g:(g.rep>g.est).shift(1).rolling(3,min_periods=2).mean(),include_groups=False).reset_index(level=0,drop=True)
E=m[m.amc|m.bmo][['p','s','t','pe','rep','est','prevbeat']].drop_duplicates(['p','s']);Q=Q.merge(E,on=['p','s'],how='left')
Q['sur']=(Q.rep-Q.est)/Q.price*100;k=Q.rep.notna();Q['qt']=Q.date.dt.to_period('Q').astype(str)
Q.loc[k,'sq']=np.ceil(Q[k].groupby('qt').sur.rank(pct=True)*5);Q['react']=Q.r1*100/Q.adr
print('reports in the $5+/$20M panel',k.sum(),'on ADR5+',(k&(Q.adr>=5)).sum(),'beat share',(Q.rep>Q.est)[k].mean())
print('reaction-day move by surprise fifth (avg %, share up 5%+, share down 5%+)');g=Q[k].groupby('sq');print(pd.DataFrame({'move':g.r1.mean()*100,'med':g.r1.median()*100,'up5':g.r1.apply(lambda x:(x>=.05).mean()*100),'dn5':g.r1.apply(lambda x:(x<=-.05).mean()*100)}).round(1))
def table(H,C): 
    D=pd.DataFrame({a:stat(H,x) for a,x in C.items() if x.sum()>30}).T;return D[['n','hit5','bad5','hit42','bad42','hit42_V','e5','te5','e42','te42']].round(2).to_string()
# last report's surprise carried for 42 sessions
Q=Q.sort_values(['s','p']);gs=Q.groupby('s');Q['lsq']=gs.sq.ffill();Q['lp']=Q.p.where(k).groupby(Q.s).ffill();Q['lre']=Q.react.where(k).groupby(Q.s).ffill();Q['since']=Q.p-Q.lp
for nm,a,b in(('PICK 2020-04..2022-10','2020-04-01','2022-10-31'),('CHECK 2023+','2023-01-03','2026-12-24')):
    for un,ad in(('all',0),('ADR 5%+',5)):
        H=Q[(Q.date>=a)&(Q.date<=b)&(Q.adr>=ad)];r=H.rep.notna();lead=(H.rs>=80)&(H.offhi>=-.2);up=H.react>=1.5;dn=H.react<=-1.5
        C={'any report day':r,'no report':~r}
        for j in range(1,6): C[f'surprise fifth {j}']=H.sq==j
        C|={'big beat + jump 1.5 ADR':(H.sq==5)&up,'big beat, flat reaction':(H.sq==5)&~up&~dn,'big beat but sold off':(H.sq==5)&dn,'big miss + drop':(H.sq==1)&dn,'big miss but jumped':(H.sq==1)&up,'any jump':r&up,
            'jump+beat+leader':(H.sq>=4)&up&lead,'jump+beat+volume3x':(H.sq>=4)&up&(H.rv1>=3),'within 42d of big beat+jump':(H.lsq==5)&(H.lre>=1.5)&H.since.between(1,42),'within 42d of big miss+drop':(H.lsq==1)&(H.lre<=-1.5)&H.since.between(1,42),'within 42d of any big beat':(H.lsq==5)&H.since.between(1,42)}
        print(nm,un);print(table(H,C))
# how much of the moves are earnings, 2020-04 on
e=pd.read_parquet('data/events.parquet');drop=pickle.load(open('data/drop.pkl','rb'));e=e[(e.price>=5)&(e.dv>=20)&~e.s.isin(drop)&(e.launch>='2020-07-01')];e['b']=e.L+e.jbest
key={(a,b):(x,y) for a,b,x,y in zip(m.p,m.s,m.rep,m.est)};z=[key.get((int(b),int(s))) for b,s in zip(e.b,e.s)];e['earn']=[x is not None for x in z];e['beat']=[x is not None and x[0]>x[1] for x in z];e['miss']=[x is not None and x[0]<x[1] for x in z]
inw={};[inw.setdefault(s,[]).append(p) for p,s in zip(m.p,m.s)];e['inside']=[any(L<q<=h for q in inw.get(s,[])) for s,L,h in zip(e.s,e.L,e.hit)]
e['size']=pd.cut(e.bestday,[0,.1,.15,.2,.3,99]).astype(str)
print(e.groupby('grp')[['earn','beat','miss','inside']].mean().round(3));print(e.groupby(['grp','size'])[['earn','beat','miss']].mean().round(2),e.grp.value_counts())
# before the report: who jumps?
Q['fut']=Q.groupby('s').react.shift(-1);n=Q.groupby('s').rep.shift(-1).notna()&(Q.groupby('s').p.shift(-1)==Q.p+1);X=Q[n].copy();X['fr']=X.groupby('s').r1.shift(0);X['nr']=Q.groupby('s').r1.shift(-1)[n];X['pb']=Q.groupby('s').prevbeat.shift(-1)[n];X['ps']=X.lsq
for lab,mm in {'all ADR5+':X.adr>=5,'beat last 3':(X.adr>=5)&(X.pb==1),'beat 0-1 of last 3':(X.adr>=5)&(X.pb<=.34),'last surprise top fifth':(X.adr>=5)&(X.ps==5),'RS80+':(X.adr>=5)&(X.rs>=80),'RS<50':(X.adr>=5)&(X.rs<50)}.items():
    for a,b in(('2020-04-01','2022-10-31'),('2023-01-03','2026-12-24')):
        y=X[mm&(X.date>=a)&(X.date<=b)];print(lab,a[:4],len(y),'next-day reaction avg %.2f med %.2f up10 %.1f dn10 %.1f'%(y.nr.mean()*100,y.nr.median()*100,(y.nr>=.1).mean()*100,(y.nr<=-.1).mean()*100))
