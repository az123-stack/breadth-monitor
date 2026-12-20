from bt import *
irx=load('IRX').close; zero=pd.Series(0.0,index=irx.index)
spy=load('SPY'); qqq=load('QQQ')
es,_=backadjust(load('ES%3DF'),spy); nq,_=backadjust(load('NQ%3DF'),qqq)
sets={'SPY':(spy,irx),'QQQ':(qqq,irx),'ES':(es,zero),'NQ':(nq,zero)}
def perfc(df,pos,cash,s,e,cost=0.0005):
    m,eq=perf(df,pos,cash,s,e)
    # apply cost per switch approx
    p=pd.Series(pos,index=df.index).shift(1).fillna(0)[s:e]
    sw=p.diff().abs().fillna(0)
    yrs=len(p)/252; tot=eq.iloc[-1]*np.prod(1-cost*sw.values)
    return tot**(1/yrs)-1, m['MaxDD']
rows=[]
for nm,(df,cash) in sets.items():
    strats={'Buy&hold':np.ones(len(df)),'200d MA':ma_filter(df)}
    for thr in [0.10,0.15,0.20]:
        strats[f'AVWAP {int(thr*100)}% weekly']=run(df,thr,'weekly')[0]
        strats[f'AVWAP {int(thr*100)}% wk, half size']=run(df,thr,'weekly',reduced=0.5)[0]
    for k,p in strats.items():
        r=[nm,k]
        for s,e in [('2001-01-01','2013-12-31'),('2014-01-01',None),('2001-01-01',None)]:
            c,d=perfc(df,p,cash,s,e); r+= [round(c*100,1),round(d*100,1)]
        rows.append(r)
t=pd.DataFrame(rows,columns=['mkt','strategy','CAGR 01-13','DD 01-13','CAGR 14-26','DD 14-26','CAGR all (net)','DD all'])
pd.set_option('display.width',200); print(t.to_string())
t.to_csv('halves.csv')
