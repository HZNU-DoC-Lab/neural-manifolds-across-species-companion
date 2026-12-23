from pathlib import Path
import pandas as pd, numpy as np
p=Path(__file__).resolve().parent
for row in pd.read_csv(p/'panels.csv').itertuples():
    assert len(pd.read_csv(p/row.file))==row.rows,row.panel
def panel(name):
    return pd.read_csv(p/'source'/(name+'.csv'))
def series(name,task):
    return panel(name).query('group==@task').pivot(index='subject',columns='label',values='value')[['Initial','Early','Final']]
for group in ['Acc','Upd','Mem','Disc','Act']:
    acc,sim=series('F3c',group),series('F3h',group)
    late=panel('S3f').query('group==@group').set_index('subject').sort_index()
    assert late.index.equals(sim.index) and np.allclose(late.value,sim.Final-sim.Early)
    assert np.allclose(late.change_pp,acc.Final-acc.Early)
    assert (late.same_score==acc.Final.eq(acc.Early)).all()
    same=late[late.same_score]
    if group=='Act': assert len(same)==6 and (same.value<0).all()
    if group=='Acc': assert len(same)==8 and (same.value>0).all()
    print(group,'equal scores',len(same),'higher similarity',sum(same.value>0),'lower similarity',sum(same.value<0))
    delta=panel('F3g').set_index('label').loc[group]
    assert np.allclose(sim.Final-sim.Initial,[delta['seed_'+str(i)] for i in sim.index])
    assert np.isclose((sim.Final-sim.Initial).mean(),delta.value)
    if group=='Act':
        assert (sim.Early>sim.Initial).all() and (sim.Final<sim.Early).all() and (sim.Final<sim.Initial).sum()==9
    print(group,'Accuracy',acc.mean().round(4).tolist(),'Similarity',sim.mean().round(4).tolist())
assert panel('F2j').value.sum()==500
assert list(panel('S2d').n)==[8,7]
assert np.allclose(panel('F1g').value[:3],[-.324,-.024,.007],atol=.0001)
assert np.isclose(panel('F1g').value.iloc[0],panel('F1f').value.mean())
assert np.allclose(panel('F4j').value,panel('S6f').value)
a=panel('F4b').groupby('label').value.mean()
b=panel('F4g').groupby('label').value.mean()
assert np.isclose((b.Linear-b.Cut)/(a.Intact-a.Cut),.565,atol=.0005)
assert np.allclose([a.Intact,a.Cut,b.Linear],[85.47,52.03,70.94],atol=.005)
print('Panel and checkpoint checks passed.')
