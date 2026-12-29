"""Rebuild the per-seed descriptive comparison in Supplementary Fig. 3f."""
import pandas as pd
from pathlib import Path
path=Path(__file__).resolve().parent/'source'
def read(panel):
    d=pd.read_csv(path/(panel+'.csv'))
    return d.pivot(index=['group','subject'],columns='label',values='value').sort_index()
a,s=read('F3c'),read('F3h')
assert a.index.equals(s.index) and len(s)==50
d=pd.DataFrame({'label':'Late change','kind':'unit','value':s.Final-s.Early,'unit':'Δρ','source':'F3h, F3c','early_rho':s.Early,'final_rho':s.Final,'early_accuracy':a.Early,'final_accuracy':a.Final,'change_pp':a.Final-a.Early,'same_score':a.Final.eq(a.Early)})
d.reset_index().to_csv(path/'S3f.csv',index=False)
for task in ['Acc','Upd','Mem','Disc','Act']:
    x=d.loc[task]
    print(task,'equal accuracy',x.same_score.sum(),'of',len(x),'higher similarity',sum(x.value>0),'lower',sum(x.value<0))
