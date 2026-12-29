"""Render the four main and six supplementary figures from their individual source tables."""
from pathlib import Path
import os,sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, ticker, patches as patch
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
out=here.parent/'outputs'/'paper'
out.mkdir(exist_ok=True,parents=True)
os.environ.setdefault('SOURCE_DATE_EPOCH','1797638400')
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'font.size':7,'axes.titlesize':8,'axes.labelsize':7,'xtick.labelsize':6.6,'ytick.labelsize':6.6,
 'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'NMAS11','axes.linewidth':.55,
 'xtick.major.width':.5,'ytick.major.width':.5,'xtick.major.size':2,'ytick.major.size':2,
 'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#6C8190',
 'axes.labelcolor':'#294256','xtick.color':'#294256','ytick.color':'#294256'})
navy,teal,gold,blue,plum='#193D70','#087D77','#B76A19','#507FA8','#94587E'
colors=[navy,teal,plum,blue,gold]
ink='#122E46'
meta={
'F1':('Visual correspondence and task matching','Cross-system designs|Error reduction|Visual correspondence|Discrimination|Mouse action selection|Individual mice|Comparator choice|Evidence accumulation|Memory maintenance|Rule updating'),
'F2':('Neural activity across states','Within-mouse design|Firing rates|Anaesthetic effect|Recovery|Recovery contrasts|Stimulus decoding|Sleep|Human responsiveness|Mouse propagation|Disruption classifier'),
'F3':('Learning across architectures','Cross-architecture design|Reference networks|TCN performance|TCN task geometry|Reference similarity|Final reference advantage|Change from initial|Mean trajectory|Performance and similarity|Language adaptation'),
'F4':('Communication and functional rescue','Intervention and readout design|GRU memory|Local memory|Choice in module B|Communication cut|GRU coordination|Memory rescue|Readout contrasts|Linear readout gain|Biological prediction'),
'S1':('Reliability and control selection','Spectral reliability|Visual gain · F|Visual gain · N|Same operation|Selected alternative|Leave one mouse out|Selected alternative|Closest model properties|Rat-selected alternative'),
'S2':('Recovery, propagation and primate state','Baseline firing|Poststimulus firing|Net firing|Rate-matched propagation|Primate dimension|Adjusted firing'),
'S3':('Similarity to the trained reference','Accumulation|Updating|Maintenance|Discrimination|Action selection|Final minus early'),
'S4':('Behaviour, local representations and coordination','Behaviour|Content in A|Content in B|Choice in B · refitted|Choice in B · fixed|Content in B · fixed|Local geometry|Coordination'),
'S5':('Readout adaptation on two probe sets','Gain on 32 probes|Gain on 512 probes|Alignment over sham|Alignment selectivity'),
'S6':('Matched perturbations and biological prediction','Behaviour|Readability|Coordination|Generic shift vs model|Mismatched vs model|Zero change vs model')}
units={'pp':'Accuracy change (pp)','Δr':'Correlation difference','Δρ':'Rank correlation change','Hz':'Firing rate (Hz)','Log loss':'Log loss reduction','Scaled MSE':'Scaled error reduction','%':'Accuracy (%)','r':'Correlation','ρ':'Rank correlation','MSE × 1000':'MSE reduction (×1,000)','Δ score':'Score change','Δ dimension':'Anaesthesia − awake'}
overrides={'F1i':'Delay − chance (pp)','F1j':'Same − best (Δr)','F1d':'Same − best (Δr)','F1g':'Same − control (Δr)','S2f':'Adjusted Iso − awake (Hz)','F2c':'Iso − awake (Hz)','F2e':'Baseline change (Hz)','F2f':'Iso − reference (pp)','F2g':'Slow fraction change (pp)','F3f':'Trained − initial (Δρ)','F3g':'Final − initial (Δρ)','F3j':'Gain (pp)','F4j':'Zero error − AI error (pp)','F4i':'Linear − cut (pp)','S4g':'Similarity change (Δr)','S6b':'Readability change (pp)','S1f':'Mean Δr after omission','S1i':'Same − selected (Δr)'}
def source(k):
    return pd.read_csv(here/'source'/(k+'.csv'),keep_default_na=False,dtype={'group':str,'label':str})
def pal(n):return [navy,gold] if n==2 else colors
def zero(ax,h=False):
    (ax.axvline if h else ax.axhline)(0,color='#8DA4B6',lw=.6,ls=(0,(3,2)),zorder=0)
def labels(ax,title,seq,cols):
    n=len(seq)
    h=[Line2D([],[],lw=0,marker='o',markersize=3.5,color=col,label=x)for x,col in zip(seq,cols)]
    ax.legend(handles=h,frameon=False,loc='lower left',bbox_to_anchor=(-.04,1.018),ncol=n,
        borderaxespad=0,handletextpad=.16,handlelength=.9,columnspacing=.68,fontsize=6.3)
def forest(ax,d,k):
    labs=list(d.label.unique());groups=list(d.group.unique());ng=len(groups);C=pal(ng)
    y=np.arange(len(labs))
    if ng>1:labels(ax,k,groups,C)
    for _,r in d.iterrows():
        g=groups.index(r.group);yy=labs.index(r.label)+(g-(ng-1)/2)*.27
        c=C[g]
        if 'lo'in d and r.lo!='':ax.plot([r.lo,r.hi],[yy,yy],c=c,lw=1.1,solid_capstyle='round')
        ax.plot(r.value,yy,'D' if k in ['F3f','F3g'] else 'o'if not g else 's',mec='white',mew=.45,ms=4.2,c=c)
    ax.set_yticks(y,labs);ax.set_ylim(len(labs)-.48,-.52)
    if k=='F3f' or k=='F3g':
        vals=pd.read_csv(here/'source'/(k+'.csv'),keep_default_na=False)
        # Point clouds show the paired seed differences from the source table.
        for j,rr in vals.iterrows():
            x=np.array([rr['seed_'+str(i)] for i in range(1000,1010)])
            ax.scatter(x,j+np.linspace(-.175,.175,len(x)),s=5,c=teal,alpha=.53,lw=0,zorder=1)
    ax.set_xlabel('Control error − AI error (pp)' if k in ['S6d','S6e','S6f'] else overrides.get(k,units[d.unit.iloc[0]]))
    ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
    if k!='F1c':zero(ax,True)
    if k in ['F1i','F1j']:ax.set_ylim(.8,-.8)
    ax.margins(x=.11)
def diagram(ax,d,k):
    ax.axis('off')
    for line in (0,1):
        for j,l in enumerate(d[d.group==str(line)].label):
            x=.004+j*.350;y=.55-line*.49
            ax.add_patch(patch.FancyBboxPatch((x,y),.29,.355,boxstyle='round,pad=.004,rounding_size=.015',
                fc=['#EDF3F9','#F8F0E6','#E8F4F0'][j],ec=['#A5BCD0','#DAC5AA','#A1C8BB'][j],lw=.55))
            ax.text(x+.145,y+.178,l,weight='bold',ha='center',va='center',fontsize=7.1,color=ink)
            if j<2 and not (line and k in ['F4','F3']):
                ax.annotate('',(x+.344,y+.18),(x+.298,y+.18),arrowprops=dict(arrowstyle='<->' if k=='F4' else '->',color=blue,lw=.8))
    ax.set(xlim=(0,1),ylim=(0,1))
def paired(ax,d,k):
    groups=list(d.group.unique());labs=list(d.label.unique());n=len(groups);C=pal(n)
    if n>1 and k!='F3e':labels(ax,k,groups,C)
    for i,(g,c) in enumerate(zip(groups,C)):
        b=d.loc[d.group==g].pivot(index='subject',columns='label',values='value')[labs]
        x=np.arange(len(labs))+(i-(n-1)/2)*.13
        if k=='F3e':x=np.array([i-.23,i+.23])
        ax.plot(x,b.T,color=c,lw=.42,alpha=.28,marker='o',markersize=1.55)
        ax.plot(x,b.mean(),color=c,lw=1.35,marker='D',ms=3.6,mec='white',mew=.4)
    if k=='F3e':
        ax.set_xticks(range(n),groups);ax.set_xlabel('Left, initial    Right, trained')
    else:ax.set_xticks(range(len(labs)),labs)
    ax.margins(x=.12,y=.13)
    ax.set_ylabel('Similarity (ρ)' if k=='F3e' or k.startswith('S3') else 'Decoding (%)' if k in ['F4c','F4d'] else units[d.unit.iloc[0]])
    if k in ['F4b','F4g','F4c','F4d']:ax.set_ylim(min(0,ax.get_ylim()[0]),105);ax.set_yticks([0,25,50,75,100])
    if k.startswith('S3'):ax.set_ylim(-.55,1.05);zero(ax)
    if k=='F1e':zero(ax)
def plot(ax,k):
    d=source(k)
    if k=='S6c':
        d[['value','lo','hi']]*=1000
        overrides[k]='Score change (×1,000)'
    if k=='S3f':
        labs=list(d.label.unique())
        zero(ax,True)
        for i,lab in enumerate(labs):
            b=d[d.label==lab]
            ax.scatter(b.value,i+np.linspace(-.24,.24,len(b)),s=11,
                       facecolors=[navy if q=='Equal' else 'white' for q in b.group],
                       edgecolors=navy,linewidths=.65)
        ax.set_yticks(range(len(labs)),labs)
        ax.invert_yaxis()
        ax.set_xlabel('Δρ (filled = same accuracy)')
        return
    if k in ('F1e','F3e','F4b','F4c','F4d','F4g') or k.startswith('S3'):paired(ax,d,k)
    elif k in ('F2b','F2d','F1h','F2g'):
        labs=list(d.label.unique());gs=list(d.group.unique());n=len(gs);C=pal(n);x=np.arange(len(labs))
        if n>1:labels(ax,k,gs,C)
        for i,g in enumerate(gs):
            b=d[d.group==g].set_index('label').loc[labs]
            y=b.value.to_numpy()
            xx=x+(i-(n-1)/2)*.73/n
            ax.bar(xx,y,.665/n,color=C[i]if n>1 else [navy,gold,teal][:len(y)],alpha=.85)
            if 'lo'in b:ax.errorbar(xx,y,[y-b.lo,b.hi-y],fmt='o',ms=2.4,lw=.85,color=ink)
        ax.set_xticks(x,labs);ax.set_ylabel(overrides.get(k,units[d.unit.iloc[0]]));ax.margins(y=.15)
        if k=='F1h':zero(ax)
    elif k in ('F1f','S1b','S1c','S1d','S1e','S1f'):
        x=np.arange(1,len(d)+1);y=d.value
        if k=='S1f':
            ax.plot(x,y,'o-',color=teal,lw=.7,ms=3.5);ax.axhline(y.mean(),ls='--',color=ink,lw=.5)
        else:
            ax.bar(x,y,color=np.where(y>=0,teal,gold),width=.76)
            zero(ax)
        ax.set_xticks([1,len(x)//2,len(x)])
        ax.set_xlabel('Anonymous order' if k in ('S1b','S1c') else 'Omitted mouse rank' if k=='S1f' else 'Mouse rank')
        ax.set_ylabel(overrides.get(k,units[d.unit.iloc[0]]))
    elif k=='S1a':
        b=d[d.kind=='unit'].value
        ax.scatter(range(1,len(b)+1),b,c=blue,s=8)
        ax.axhline(b.mean(),color=navy,lw=.8);ax.set_xlabel('Wild-type record');ax.set_ylabel('Spectral repeatability')
    elif k=='F2j':
        vals=d.value.tolist();v=[vals[0],vals[1],sum(vals[2:])]
        assert sum(v)==500
        x=np.arange(500)
        ax.scatter(x%25,19-x//25,c=np.repeat([navy,gold,blue],v),marker='s',s=10,lw=0)
        labels(ax,k,['Cut','Loss','Other'],[navy,gold,blue])
        ax.axis('off');ax.set(xlim=(-1,25),ylim=(-1,20))
    elif k in ('F3c','F3d','F3h','F3i'):
        labs=list(d.group.unique())
        for i,(g,c) in enumerate(zip(labs,colors)):
            b=d[d.group==g]
            if k=='F3i':ax.scatter(b.accuracy,b.value,s=12,c=c,marker='osD^v'[i],alpha=.8,lw=.2,ec='white')
            else:
                y=b.groupby('label',sort=False).value.mean()
                ax.plot(range(3),y,marker='osD^v'[i],lw=1.1,c=c,ms=3.6,mew=.35,mec='white')
                ax.set_xticks(range(3),y.index)
        ax.set_ylabel({'F3c':'Accuracy (%)','F3d':'Task geometry (ρ)','F3h':'Trained similarity (ρ)','F3i':'Trained similarity (ρ)'}[k])
        if k=='F3i':ax.set_xlabel('Final accuracy (%)')
        ax.margins(x=.1,y=.12)
    else:forest(ax,d,k)
    for axis in [ax.xaxis,ax.yaxis]:
        if isinstance(axis.get_major_locator(),ticker.AutoLocator):axis.set_major_locator(ticker.MaxNLocator(nbins=4,min_n_ticks=2))
def draw(k):
    title,names=meta[k];names=names.split('|')
    main=k.startswith('F')
    nc=3 if main or k in ['S1','S4'] else 2
    nr=3 if len(names)>4 else 2
    H=8.72 if main else 7.6 if nr==3 else 5.35
    W=7.16
    fig=plt.figure(figsize=(W,H))
    fig.text(.02,1-.18/H,('Fig. '+k[1] if main else 'Supplementary Fig. '+k[1])+'   |   '+title,fontsize=10,va='center',weight='bold',color=ink)
    fig.add_artist(Line2D([.02,.98],[1-.345/H]*2,transform=fig.transFigure,color='#B2C4D3',lw=.7))
    offset=.49
    if main:
        fig.text(.02,1-.463/H,'a',weight='bold',fontsize=9,color=ink,va='top')
        diagram(fig.add_axes([.067,1-1.14/H,.91,.74/H]),source(k+'a'),k)
        offset=1.35
    if k=='F3':
        for i,lab in enumerate(['Acc','Upd','Mem','Disc','Act']):
            fig.text(.23+.125*i,1-1.24/H,'●  '+lab,color=colors[i],fontsize=7,ha='center',weight='bold')
        offset+=.14
    h=(H-offset-.08)/nr;w=.97/nc
    for n in range(len(names)-int(main)):
        j=n+int(main);code=k+chr(97+j)
        l=.015+(n%nc)*w;top=1-(offset+h*(n//nc))/H
        fig.text(l,top,chr(97+j),color=ink,weight='bold',fontsize=9,va='top')
        fig.text(l+.032,top-.007/H,names[j],weight='bold',fontsize=7.8,color=ink,va='top')
        margin=.65 if code in ('F1g','F2f','F4h','F3j','F2e','F2c','S2a','S2b','S2c','S2d','S6a','S6b','S6c') else .56
        if code.startswith('S6'):margin=.8
        if code=='F4h':margin=.73
        if code in ['F1i','F1j']:margin=.63

        if code=='S4h':w*=1.96
        ax=fig.add_axes([l+margin/W,top-(h-.43)/H,w-(margin+.18)/W,(h-.93)/H])
        plot(ax,code)
    for ext in ['pdf','png','svg']:
        fig.savefig(out/f'{k}.{ext}',dpi=300,facecolor='white')
    svg=out/f'{k}.svg'
    svg.write_bytes(('\n'.join(line.rstrip() for line in svg.read_text('utf8').splitlines())+'\n').encode())
    plt.close(fig)
if __name__=='__main__':
    for k in sys.argv[1:] or meta:draw(k)
