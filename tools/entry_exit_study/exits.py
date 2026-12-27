import pickle,sys
from ee import *
o=pickle.load(open('data/sigs.pkl','rb'))
X={'50-day (baseline)':(0,0.,126),'trail 3 ADR':(1,3.,126),'trail 5 ADR':(1,5.,126),'trail 25%':(2,.25,126),'target +20%':(3,.2,126),'target +50%':(3,.5,126),'target 3R':(9,0,126),'10 days':(4,0.,10),'21 days':(4,0.,21),'63 days':(4,0.,63),'126 days':(4,0.,126)}
def go(g,X):
    out={}
    for k,(ex,par,cap) in X.items():
        # 3R depends on each stock's ADR, so it runs one row at a time through the same exit
        out[k]=(run(g,ex,par,cap),run(g,ex,par,cap,busy=False)) if ex!=9 else (r3(g,True),r3(g,False))
    return out
def r3(g,busy):
    out=[];bz={}
    for t in g.sort_values(['e','rs'],ascending=[True,False]).itertuples():
        if busy and bz.get(t.s,-1)>=t.e: continue
        if t.px>C[t.p,t.s]*(1+1.5*t.adr): continue
        rk=2*t.adr;x,xp=exit_(t.e,t.s,t.px,t.adr,t.px*(1-rk),3,3*rk,126,t.dl,0.,O,H,L,C,s50,last)
        if x<0: continue
        bz[t.s]=x;r=xp/t.px-1-2*COST;out.append((t.Index,t.p,t.s,t.e,x,t.px,r,r/rk,rk,t.adr,t.rs))
    return pd.DataFrame(out,columns='sig p s e x px r R risk adr rs'.split())
if __name__=='__main__':
    ph=sys.argv[1];pool=sys.argv[2];d=o[ph];g=e_open(d[pool]);A,B=d['A'],d['B']
    if ph=='val': X={k:X[k] for k in('50-day (baseline)','trail 3 ADR')}  # only the exit chosen on 2016-2022
    if ph=='disc': B=int(np.searchsorted(cal,pd.Timestamp('2022-12-30')))
    pd.set_option('display.width',250);R=go(g,X);b=R['50-day (baseline)'][1];rows={}
    for k,(T,U) in R.items():
        # paired on identical signals: every signal traded under both exits, overlaps allowed
        rows[k]={**stats(T),**{'p_'+a:z for a,z in paired(U,b).items()},**ports(T[T.x<=B],A,B)}
    D=pd.DataFrame(rows).T.round(3);print(ph,pool);print(D.to_string());D.to_csv(f'data/res_exits_{ph}_{pool}.csv')
