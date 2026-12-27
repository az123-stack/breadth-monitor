import pandas as pd,numpy as np,sys
F='adr dv price r1 r5 r10 r21 r63 r126 r252 rs offhi offlo ma10 ma21 ma50 ma200 ma50slope rng5 rng10 adr5_60 rv1 rv5 rv20_120 maxrv10 maxgap10 maxgap63 ep10 ep63 clv r1adr n20_252 age udvol peer5 peer21 peerm'.split()
def prep(Q):
    Q['adrb']=np.ceil(Q.groupby('p').adr.rank(pct=True)*10).astype('int8')
    Q['mon']=Q.date.dt.to_period('M').astype(str)
    for y in('hit5','bad5','hit42','bad42'): Q['x_'+y]=Q.groupby(['p','adrb'])[y].transform('mean')
    # return beyond same-day same-volatility stocks (winsorised so one name can't dominate)
    for y,l in(('h5',.6),('h42',1.5)):
        w=Q[y].clip(-1,l);Q['e_'+y]=w-w.groupby([Q.p,Q.adrb]).transform('mean')
    return Q
def stat(Q,m):
    q=Q[m];r={'share':m.sum()/len(Q),'n':len(q)}
    for k in('5','42'):
        for y in('hit','bad'):
            a=q[y+k];r[y+k]=a.mean()*100;r[y+k+'_L']=a.mean()/Q[y+k].mean();r[y+k+'_V']=a.sum()/q['x_'+y+k][a.notna()].sum()
        z=(q['hit'+k]-q['x_hit'+k]).groupby(q.mon).mean().dropna();r['t'+k]=z.mean()/z.std()*len(z)**.5
        r['e'+k]=q['e_h'+k].mean()*100;w=q['e_h'+k].groupby(q.mon).mean().dropna();r['te'+k]=w.mean()/w.std()*len(w)**.5
    return r
def quint(Q,f):
    if f in('ep10','ep63'): return Q[f].where(Q[f].notna()).map({0:1,1:5})
    if f in('peer5','n20_252'): 
        return pd.cut(Q[f],[-1,0,.05,.15,1] if f=='peer5' else [-1,0,2,5,99],labels=[1,2,4,5]).astype(float)
    if f=='age': return pd.cut(Q[f],[0,63,126,252,504,99999],labels=[1,2,3,4,5]).astype(float)
    return np.ceil(Q.groupby('p')[f].rank(pct=True)*5)
if __name__=='__main__':
    Q=prep(pd.read_parquet('data/Q.parquet').query("date<='2022-10-31' and date>='2016-04-01'"))
    out=[]
    for f in F:
        q=quint(Q,f)
        for b in sorted(q.dropna().unique()): out.append(dict(f=f,b=int(b),**stat(Q,q==b)))
    D=pd.DataFrame(out);D.to_parquet('data/fac_disc.parquet')
    pd.set_option('display.width',260);print(D.drop(columns=['n']).round(2).to_string())
