"""Assemble manuscript data from paired rescue inference and archived inputs."""
import ast
import hashlib
from pathlib import Path
from collections import defaultdict
import pandas as pd
import numpy as np
from functools import lru_cache
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
try:
    import rescue_statistics as rs
    from analysis import scientific_input
finally:
    sys.path.pop(0)
if 'inferred' not in globals():
    inferred = rs.write_outputs(rs.inputs(), HERE.parent / 'outputs')
rs.compare(inferred, pd.read_csv(HERE.parent / 'data/checks/rescue-effects.csv'))
dest = HERE.parent/'outputs'/'publication'
OUT = dest/'source'
OUT.mkdir(exist_ok=True,parents=True)
P = defaultdict(list)
tasks = ['accumulation','updating','maintenance','discrimination','action_selection']
short = ['Acc','Upd','Mem','Disc','Act']
groups = [('modular_'+f,t) for f in ['gru','rnn'] for t in ['maintenance','accumulation']]
labels = ['GRU mem','GRU acc','RNN mem','RNN acc']
def origin(key):
    if key.startswith('@'): return HERE.parent/'data/checks'/(key[1:]+'.csv')
    if key.startswith('#'): return HERE.parent/'data/figures'/(key[1:]+'.csv')
    return HERE/'frozen'/(key+'.csv')

@lru_cache(None)
def data(src):
    if src == '@rescue-effects':
        return inferred
    if src == 'rescue':
        frame = pd.read_csv(origin(src), float_precision='round_trip')
        rs.locked(frame)
        return frame.sort_values('seed', kind='stable')
    file = scientific_input(origin(src).relative_to(HERE.parent).as_posix())
    return pd.read_csv(file,keep_default_na=False,float_precision='round_trip')

def pick(src,**where):
    df=data(src)
    for k,v in where.items():
        df=df[df[k].astype(str)==str(v)]
    assert len(df), (src,where)
    return df

def one(src,**where):
    rows=pick(src,**where)
    assert len(rows)==1,(src,where,len(rows))
    return rows.iloc[0]

def row(panel,src,label,value,unit,group='',subject='',kind='estimate',**kw):
    P[panel].append(dict(label=label,group=group,subject=subject,kind=kind,value=value,
                         unit=unit,source=src,**kw))

def effect(panel,src,label,r,unit,scale=1,group='',metric='change',**kw):
    lo,hi=ast.literal_eval(r.ci95) if 'ci95' in r else (r.lo,r.hi)
    row(panel,src,label,float(r[metric])*scale,unit,group,
        lo=float(lo)*scale,hi=float(hi)*scale,n=kw.pop('n',r.get('n',r.get('n_individuals',''))),
        p=r.get('p',r.get('p_signflip_two_sided','')),holm=r.get('holm',''),**kw)

def point(panel,src,label,y,unit,subject,group='',**kw):
    row(panel,src,label,y,unit,group,subject,'unit',**kw)

# The design cells are explanatory labels. No synthetic observations enter the panels.
for i,steps in enumerate([
    [('178 images','Macaque IT + pixels','Human EEG'),('Rule × stimulus','Same vs other task','Neural distances')],
    [('Awake','Isoflurane','Recovery'),('Baseline  −500 to 0 ms','Pulse  0 ms','Response  25–500 ms')],
    [('Five operations','10 TCN seeds each','Three checkpoints'),('Initial reference','Final TCN','Trained reference')],
    [('Module A','Bidirectional cut','Module B'),('Original head','Orthogonal alignment','Linear readout')]
],1):
    for lane,step in enumerate(steps):
        for j,t in enumerate(step):row(f'F{i}a','design',t,j,'order',str(lane),kind='design')

for m in 'FN':
    for what,g in [('gain','Image'),('specific','Shuffle'),('rho','')]:
        r=one('#F17',monkey=m,measure=what)
        effect('F1c' if not g else 'F1b','#F17',m,r,'r' if not g else 'MSE × 1000',
               1 if not g else 1000,g,'mean_effect',base=r.base_mean,joint=r.joint_mean,
               mismatch=r.shuffled_mean,positive=r.positive)
    src='visual'+m
    for j,r in data(src).iterrows():
        point('S1'+('b' if m=='F' else 'c'),src,str(j+1),r.gain*1000,'MSE × 1000',j+1)
for _,r in pick('disc',transform='counts').iterrows():
    row('F1d','disc',r.area,r.mean_change,'Δr',n=1,same=r.same,alternative=r.other,anchors=r.models)
a=pick('action',panel='all')
assert a.groupby('individual').anchor.nunique().eq(59).all() and len(a)==12*59
mice=a.groupby('individual')[['action_selection','outside','nearest','random','untrained','mean_alt']].mean()
diff=(mice.action_selection-mice.outside).sort_values()
for i,(m,y) in enumerate(diff.items()):
    r=mice.loc[m]
    for lab,k in [('Same','action_selection'),('Selected','outside')]:
        point('F1e','action',lab,r[k],'r',m)
    point('F1f','action',str(i+1),y,'Δr',m)
    for j,k in enumerate(['action_selection','outside']):
        point('S1'+'de'[j],'action',str(i+1),r[k],'r',m)
    point('S1f','action',str(i+1),diff.drop(m).mean(),'Δr',m,omitted=m)
r=one('@action-original',measure='diff')
np.testing.assert_allclose([diff.mean(),min(diff.drop(m).mean() for m in diff.index),
    max(diff.drop(m).mean() for m in diff.index)],[r.change,r.loo_min,r.loo_max])
for key,lab in zip(['outside','nearest','mean_alt','untrained','random'],['Selected','Nearest','Mean','Untrained','Random']):
    r=one('action_stats',panel='all',control=key)
    effect('F1g','action_stats',lab,r,'Δr',same=r.same,baseline=r.baseline,
           original_holm=one('@action-original',measure='diff').holm if key=='outside' else '')
for k,l in [('outside','g'),('nearest','h')]:
    for level in ['0.15','0.35','0.7','1.0']:
        r=one('action_stats',panel='strength-'+level,control=k)
        effect('S1'+l,'action_stats',level,r,'Δr',same=r.same,baseline=r.baseline)
for _,r in data('@lip-controls').sort_values('animal').iterrows():
    for name,k in [('Same','same'),('Mean other','mean_other'),('Shuffled','shuffled')]:
        row('F1h','@lip-controls',r.animal,r[k],'r',name,n=1)
    row('S1i','@lip-controls',r.animal,r.difference,'Δr',n=1,same=r.same,rat_pick=r.external_other)
for panel,src,lab,k,u,s in [('F1i','delay','Delay','delay_vs_chance','pp',100),
                           ('F1j','rule','Updating','vs_best','Δr',1)]:
    effect(panel,src,lab,one(src,measure=k),u,s,metric='mean_effect')
for _,r in data('worm').iterrows():
    point('S1a','worm','WT',r.spectral_repeatability,'Repeatability',r.individual)
effect('S1a','worm_stats','WT',one('worm_stats',measure='spectral_repeatability'),'Repeatability',metric='mean_effect')

# Within-animal state contrasts, on their original scales.
for src,p in [('#F1','F2b'),('#F2','F2d')]:
    for k,l in [('awake','Awake'),('isoflurane','Iso'),('recovery','Rec')]:
        if src=='#F1' and k=='recovery': continue
        if src=='#F1':
            for met,name in [('pre','Baseline'),('post','Response')]:
                row(p,src,name,pick(src,metric=met)[k].mean(),'Hz',l,n=17)
        else:row(p,src,l,pick(src,metric='pre')[k].mean(),'Hz',n=9)
for j,(met,lab) in enumerate([('pre','Baseline'),('post','Response'),('net','Net')]):
    src='@rate-effects'
    r=one(src,panel='pair',scope='gray',metric=met)
    effect('F2c',src,lab,r,'Hz',awake=r.before,iso=r.after)
    for k,l in [('isoflurane-awake','Iso − Aw'),('recovery-isoflurane','Rec − Iso'),('recovery-awake','Rec − Aw')]:
        r=one(src,panel='three',scope='gray',metric=met,contrast=k)
        if met=='pre':effect('F2e',src,l,r,'Hz')
        effect('S2'+'abc'[j],src,l,r,'Hz',before=r.before,after=r.after)
for key,k,lab in [('isoflurane-awake','fixed','Unmatched'),('isoflurane-thin','fixed','Fixed'),('isoflurane-thin','refit','Refitted')]:
    r=one('@rate-control',panel='pair',scope='MOs stimulation',contrast=key,metric=k)
    opts={}
    if lab=='Unmatched':
        orig=one('stim',panel='pair',scope='MOs',metric=k)
        assert abs(orig.change-r.change)<1e-10
        opts=dict(original_holm=orig.holm)
    effect('F2f','@rate-control',lab,r,'pp',100,**opts)
for k,lab in [('MSSV-full','Mouse'),('HMC','Human')]:
    src=k+'_effects'
    r=one(src,metric='matched_slow_fraction')
    effect('F2g',src,lab,r,'pp',100,metric='mean_effect')
for _,r in pick('state',target='response',measure='deltaC').iterrows():
    effect('F2h','state','Dose' if r.dose_control else 'No dose',r,'Log loss',metric='mean_effect')
effect('F2i','@propagation','MOs → LD',one('@propagation',panel='pair',metric='delta_C',control='native'),'Scaled MSE')
r=one('confusion',scenario='exchange_disruption')
for key,l in [('exchange_disruption','Cut'),('covariance_matched_information_loss','Loss'),('local_information_deletion','Deletion'),('mixed','Mixed')]:
    row('F2j','confusion',l,r[key],'simulations',n=sum(r.iloc[1:]))
for k,l in [('@rate-control','All'),('rate_support','Attainable')]:
    r=one(k,panel='pair',metric='delta_C',contrast='isoflurane-thin',control='native')
    effect('S2d',k,l,r,'Scaled MSE')
for _,r in data('primate').iterrows():
    row('S2e','primate',r.eyes,r.anesthesia_vs_awake,'Δ dimension',n=1,recovery=r.recovery_vs_awake)
# Five operations. Absolute changes and differences between references are distinct.
seeds=data('@tcn-seeds')
for op,lab in zip(tasks,short):
    effect('F3b','reference',lab,one('reference',operation=op,phase='pre',measure='rho_gain'),'Δρ',metric='mean_effect')
    for i,r in pick('@tcn-seeds',operation=op).iterrows():
        for phase,name in [('untrained','Initial'),('early','Early'),('final','Final')]:
            for l,k,u,m in [('c','accuracy','%',100),('d','rho','ρ',1)]:
                point('F3'+l,'@tcn-seeds',name,r[phase+'_'+k]*m,u,r.seed,lab)
            point('S3'+'abcde'[tasks.index(op)],'@tcn-seeds',name,r[phase+'_from_final'],'ρ',r.seed,lab)
        for name,k in [('Initial','final_from_untrained'),('Trained','final_from_final')]:
            point('F3e','@tcn-seeds',name,r[k],'ρ',r.seed,lab)
        point('F3i','@tcn-seeds',lab,r.final_from_final,'ρ',r.seed,lab,accuracy=100*r.final_accuracy)
    for l,k in [('f','trained vs random reference'),('g','transfer change')]:
        base='final_from_untrained' if l=='f' else 'untrained_from_final'
        vals={'seed_'+str(r.seed):r.final_from_final-r[base] for _,r in pick('@tcn-seeds',operation=op).iterrows()}
        effect('F3'+l,'#F21',lab,one('#F21',operation=op,metric=k),'Δρ',**vals)
for _,r in data('language').iterrows():
    effect('F3j','language',r.model.replace('qwen_','').replace('_','.').upper(),r,'pp')

# Primary bank behaviour and parent decoding share seeds, not trials.
T4=[]
for (f,t),lab in zip(groups,labels):
    main=pick('rescue',family=f,task=t,bank='primary')
    assert len(main)==main.seed.nunique()==20
    z=one('@cut-summary',family=f,task=t)
    def change(panel,tag,g,k,m,u):
        row(panel,'@cut-summary',tag,z[k+'_cut_minus_before']*m,u,g,
            n=z.independent_seeds,lo=z[k+'_cut_low95']*m,hi=z[k+'_cut_high95']*m,
            before=z[k+'_before']*m,after=z[k+'_cut']*m)
    for mod in ['A','B']:
        k='rdm_'+mod
        change('S4g',lab,mod,k,1,'Δr')
        T4.append(dict(model=lab,module=mod,n=z.independent_seeds,intact=z[k+'_before'],
                 cut=z[k+'_cut'],difference=z[k+'_cut_minus_before'],lo=z[k+'_cut_low95'],
                 hi=z[k+'_cut_high95'],restored=z[k+'_restored']))
    change('F4e',lab,'Accuracy','task_use',100,'pp')
    change('F4e',lab,'Content B','content_B',100,'pp')
    for panel,k,u,m in [('a','task_use','pp',100),('b','content_A','pp',100),('c','content_B','pp',100),
                        ('d','choice_B','pp',100),('h','coordination','Δ score',1)]:
        change('S4'+panel,lab,'Cut' if panel=='h' else '',k,m,u)
    for panel,mod,metric in [('e','B','choice'),('f','B','content')]:
        r=one('readout',family=f,task=t,module=mod,content=metric,decoder='reference_fixed')
        row('S4'+panel,'readout',lab,100*r.difference,'pp',lo=r.low95*100,hi=r.high95*100,n=r.independent_seeds,
            before=r.before*100,after=r.cut*100)
    alt=one('@effects',model=f,task=t,metric='coordination',contrast='span-none')
    effect('S4h','@effects',lab,alt,'Δ score',1,'Local')
    if f=='modular_gru':
        change('F4f',lab[4:],'Cut','coordination',1,'Δ score')
        effect('F4f','@effects',lab[4:],alt,'Δ score',1,'Local')
    def res(bank,method,k):
        return one('@rescue-effects',family=f,task=t,bank=bank,method=method,contrast=k)
    for bank,tag in [('primary','32'),('check','512')]:
        for method,g in [(1,'Align'),(2,'Linear')]:
            r=res(bank,method,'gain')
            effect('S5'+('a' if bank=='primary' else 'b'),'@rescue-effects',lab,r,'pp',1,g,'mean_pp',n=20)
            if method==2:effect('F4i','@rescue-effects',lab,r,'pp',1,tag,'mean_pp',n=20)
        for suffix,contrast in [('c','sham_diff'),('d','selectivity')]:
            r=res(bank,1,contrast)
            effect('S5'+suffix,'@rescue-effects',lab,r,'pp',1,tag,'mean_pp',n=20)
    if lab=='GRU mem':
        for _,r in main.iterrows():
            for l,keys,names in [('b','A B E','Intact Cut Rejoin'),('g','B C1 C2 E','Cut Align Linear Rejoin')]:
                for k,nm in zip(keys.split(),names.split()):point('F4'+l,'rescue',nm,r[k],'%',r.seed)
            for l,kind,tag in [('c','content_A','A'),('c','content_B','B'),('d','fixed_choice_B','Fixed'),('d','choice_B','Refit')]:
                for k,nm in [('A','Intact'),('B','Cut')]:
                    point('F4'+l,'rescue',nm,100*r['parent_'+kind+'_'+k],'%',r.seed,tag)
        for method,k,name in [(1,'gain','Align − cut'),(2,'gain','Fit − cut'),(2,'sham_diff','Fit − sham'),(2,'gap','Fit − rejoin')]:
            r=res('primary',method,k)
            effect('F4h','@rescue-effects',name,r,'pp',1,'','mean_pp',n=20)
for l,k in zip('abc',['accuracy','readable','coordination']):
    for _,r in pick('@operating-effects',metric=k).iterrows():
        effect('S6'+l,'@operating-effects',r.contrast.replace('exchange','Cut').replace('span','Local').replace('random','Rnd').replace('-',' − '),
               r,'Δ score' if l=='c' else 'pp',1 if l=='c' else 100)
for l,k in zip('def',['vs_generic','vs_mismatch','vs_zero']):
    for _,r in pick('gao',measure=k).iterrows():
        for panel in (['S6f','F4j'] if l=='f' else ['S6'+l]):
            effect(panel,'gao',r.site[0]+str(r.code),r,'pp',1,r.site,'mean_effect')
# Three additional panels and the accuracy-only comparator in the revised layout.
r=one('@matched-actions',panel='all',mode='nearest')
effect('F1g','@matched-actions','Accuracy',r,'Δr',same=r.same,baseline=r.other)
P['F1g'].insert(2,P['F1g'].pop())
for metric,name in zip(['pre','post','net'],['Pre','Post','Net']):
    r=one('#F4',panel='pair',contrast='isoflurane-awake',metric=metric,term='intercept')
    assert r.n==15 and r.cells==233
    effect('S2f','#F4',name,r,'Hz',cells=r.cells,se=r.se)
for op,lab in zip(tasks,short):
    g=pick('@tcn-seeds',operation=op)
    assert len(g)==g.seed.nunique()==10
    for phase,name in zip(['untrained','early','final'],['Initial','Early','Final']):
        row('F3h','@tcn-seeds',name,g[phase+'_from_final'].mean(),'ρ',lab,n=len(g))
    for _,r in g.iterrows():
        point('S3f','@tcn-seeds',lab,r.final_from_final-r.early_from_final,'Δρ',r.seed,
              'Equal' if r.early_accuracy==r.final_accuracy else 'Changed',
              early_accuracy=r.early_accuracy,final_accuracy=r.final_accuracy)
from unit_sampling import assemble
unit_panels = assemble()
for code, tbl in unit_panels.items():
    tbl.to_csv(OUT/(code+'.csv'),index=False,lineterminator='\n')
assert len(P)+len(unit_panels)==83
for p,rows in sorted(P.items()):
    df=pd.DataFrame(rows)
    if 'n' in df:df['n']=df.n.astype('Int64')
    df.to_csv(OUT/(p+'.csv'),index=False,lineterminator='\n')
out=dest/'tables'
out.mkdir(exist_ok=True)
def save(key,df):
    df.to_csv(out/(key+'.csv'),index=False,lineterminator='\n')
t1=pd.read_csv(HERE.parent/'data/comparisons.csv')
assert len(t1)==t1.id.nunique()==18
t1['sample']=['45 records','2 macaques, 10 people','1 mouse','12 mice','2 macaques, 1 reference rat','24 mice','3 mice','11 people','8 mice','55 mice','142 records','9 mice','1 macaque','10 seeds per task','10 seeds per task','3 seeds per base','20 seeds per group','13 mice, 6 conditions']
save('Table1',t1)
save('Table1_cohorts',pd.read_csv(HERE/'cohorts.csv'))
save('Table1_species',pd.read_csv(HERE/'species.csv'))
t2=data('#F21').copy()
look={'accuracy':'accuracy','task geometry':'rho','transfer change':'from_final'}
t2['early']=[pick('@tcn-seeds',operation=r.operation)['early_'+look[r.metric]].mean() if r.metric in look else '' for _,r in t2.iterrows()]
save('Table2',t2)
save('Table3',data('@rescue-effects'))
save('Table4',pd.DataFrame(T4))
early=data('original_interaction').rename(columns={'family':'model','mean':'change','holm_development_4':'holm'})
later=pick('@effects',metric='interaction')
keep=['model','task','n','change','lo','hi','holm']
variants=pd.concat([early[keep].assign(series='V2 development, Table 1',source='original_interaction'),
                    later[keep].assign(series='full dose exchange-span',source='@effects')],ignore_index=True)
assert len(variants)==8 and variants.groupby(['model','task']).size().eq(2).all()
save('Interaction_variants',variants)
files=[(k,origin(k).relative_to(HERE.parent).as_posix(),hashlib.sha256(origin(k).read_bytes()).hexdigest())
       for k in sorted({r['source'] for rows in P.values() for r in rows}.union({'original_interaction','@effects','@rescue-effects','#F21'})-{'design'})]
files.extend([(k,f,hashlib.sha256((HERE.parent/f).read_bytes()).hexdigest()) for k,f in [('cohorts','publication/cohorts.csv'),('comparisons','data/comparisons.csv'),('inventory','publication/species.csv'),('ability','data/checks/matched-actions.csv'),('MOs','data/figures/F3.csv'),('adjusted','data/figures/F4.csv')]])
for fn in sorted((HERE.parent/'data/unit_sampling').glob('*.csv')):
    files.append(('units_'+fn.stem, 'data/unit_sampling/'+fn.name, hashlib.sha256(fn.read_bytes()).hexdigest()))
save('Source_keys',pd.DataFrame(files,columns=['key','repo_path','sha256']))
print(len(P)+len(unit_panels),'panels.',len(t1),'comparisons.',len(t2),'TCN contrasts.',len(T4),'geometry rows.')
