import sys
from port import *
def gates(Q): return {'none':Q.p>0,'SPY>200d':Q.spy200>0,'SPY>50d':Q.spy50>0,'T2108>50':Q.t2108>50,'ratio10>1':Q.ratio10>1,'SPY>50d & ratio10>1':(Q.spy50>0)&(Q.ratio10>1)}
if __name__=='__main__':
    Q=load('2016-04-01','2022-10-31');S=screens(Q);A=int(Q.p.min());B=int(np.searchsorted(cal,pd.Timestamp('2022-12-30')))
    for nm in('leader+subtheme','leader+peers','leader'):
        for g,m in gates(Q).items():
            for x in(0,2):
                T=trades(Q,S[nm]&m,(0,2.,x));z=summ(T);r,_=port(T[T.x<=B],2.,None,A,B);print(f"{nm:16s} {g:20s} {['42d','','50sma'][x]:6s} n{z['n']:5d} avg{z['avg']:6.2f} med{z['med']:6.1f} R{z['R']:5.2f} vsSPY{z['vsSPY']:6.2f} t{z['t']:5.2f} | cagr{r['cagr']:6.1f} dd{r['dd']:6.1f} mar{r['mar']:5.2f}")
