import json, pandas as pd, numpy as np
def load(name):
    d=json.load(open(f'/home/user/data/{name}.json'))['chart']['result'][0]
    q=d['indicators']['quote'][0]
    df=pd.DataFrame({k:q[k] for k in ['open','high','low','close','volume']},index=pd.to_datetime(d['timestamp'],unit='s').normalize())
    if 'adjclose' in d['indicators']: df['adj']=d['indicators']['adjclose'][0]['adjclose']
    else: df['adj']=df['close']
    df=df[~df.index.duplicated(keep='last')].dropna(subset=['close'])
    return df
