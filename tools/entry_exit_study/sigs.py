import pickle
from ee import *
o={}
for nm,a,b in(('disc','2016-04-01','2022-10-31'),('val','2023-01-03','2026-12-24')):
    Q=load(a,b);S=screens(Q);g=Q.spy200>0
    o[nm]=dict(A=int(Q.p.min()),B=int(Q.p.max()),leader=signals(Q,S['leader']&g),sub=signals(Q,S['leader+subtheme']&g))
pickle.dump(o,open('data/sigs.pkl','wb'));print({k:{x:(len(y) if hasattr(y,'__len__') else y) for x,y in v.items()} for k,v in o.items()})
