import pandas as pd,numpy as np
from lock import get,conds
from fac import stat
for nm,a,b in(('DISC','2016-04-01','2022-10-31'),('VAL','2023-01-03','2026-12-24')):
    Q=get(a,b).sort_values(['s','p']);H=Q[Q.adr>=5].copy();fresh=(H.r5>=.2)&(H.r5-0>=.2)
    pv=H.groupby('s').r5.shift(1);fresh=(H.r5>=.2)&(pv<.2)
    C={'just popped 20% in 5d':fresh,'popped, RS80+ & within 20% of high':fresh&(H.rs>=80)&(H.offhi>=-.2),'popped, not >50% over 50d':fresh&(H.ma50<=.5),'popped, top sub-theme':fresh&(H.subrk>=.67),
       'pullback leader: RS80+, 5d down, above 50d':(H.rs>=80)&(H.r5<0)&H.ma50.between(0,.25)&(H.age>=252),'same+top sub-theme':(H.rs>=80)&(H.r5<0)&H.ma50.between(0,.25)&(H.age>=252)&(H.subrk>=.67),
       'quiet leader: RS80+, range<.9 normal, rv<1':(H.rs>=80)&(H.adr5_60<.9)&(H.rv1<1)&H.ma50.between(0,.25)&(H.age>=252)}
    print(nm);print(pd.DataFrame({k:stat(H,m) for k,m in C.items()}).T[['n','hit5','bad5','hit42','bad42','hit42_V','bad42_V','e5','te5','e42','te42']].round(2).to_string())
Q=get('2023-01-03','2026-12-24','data/P5.parquet');H=Q[Q.adr>=5].copy();C=conds(H)
print('wider: $5M+/day');print(pd.DataFrame({k:stat(H,m) for k,m in C.items()}).T[['n','hit5','bad5','hit42','bad42','hit42_V','bad42_V','e42','te42']].round(2).to_string())
