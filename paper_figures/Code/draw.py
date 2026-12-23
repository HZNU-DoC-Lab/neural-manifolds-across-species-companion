"""NMAS manuscript figures. Render directly from per-panel estimates and individual data."""
from pathlib import Path
import os,sys
import pandas as pd,numpy as np,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator,AutoLocator
from PIL import Image
import fitz
os.chdir(Path(__file__).resolve().parent)
proof='--proof' in sys.argv
D,B,S,T,G=['#'+v for v in '43393f 2f4c7f 839eb1 9cc7c6 ddc091'.split()]
C=[B,T,S,D,G];M=['o','s','D','^','v'];ops=['Acc','Upd','Mem','Disc','Act']
mpl.rcParams.update({'font.family':'Liberation Sans','font.size':7.1,'axes.labelsize':7.2,'axes.labelpad':2,'xtick.major.pad':2,'ytick.major.pad':2,'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.52,'axes.edgecolor':D,'xtick.major.size':2,'ytick.major.size':2,'xtick.major.width':.5,'ytick.major.width':.5,'lines.solid_capstyle':'round','svg.fonttype':'none','svg.hashsalt':'nmas19','pdf.fonttype':42,'text.color':'#141315'})
def src(k):
 d=pd.read_csv('source/'+k+'.csv',keep_default_na=False,dtype={'group':str,'label':str})
 return d
titles={
'F1':'Macaque to human|Visual correspondence|Discrimination|Mouse action selection|Individual mice|Comparator choice|Evidence accumulation|Delay decoding|Rule updating',
'F2':'Firing rates|Anaesthetic effect|Recovery|Recovery contrasts|Stimulus decoding|Slow activity in sleep|Human responsiveness|Mouse propagation|Disruption classifier',
'F3':'Reference networks|TCN performance|TCN task geometry|Final TCN similarity|Reference advantage|Change during learning|Similarity over training|Accuracy and similarity|Language adaptation',
'F4':'GRU memory|Local memory|Choice in module B|Communication cut|GRU coordination|Memory readout|Readout contrasts|Linear readout gain|Biological prediction',
'S1':'Spectral repeatability|Visual gain · macaque F|Visual gain · macaque N|Same operation|Selected alternative|Leave one mouse out|Selected alternative|Nearest alternative|Rat-selected alternative',
'S2':'Baseline firing|Poststimulus firing|Net firing|Rate-matched propagation|Primate dimensionality|Adjusted firing estimates',
'S3':'Evidence accumulation|Rule updating|Memory maintenance|Discrimination|Action selection|Late similarity change',
'S4':'Behaviour|Content in A|Content in B|Choice in B · refitted|Choice in B · fixed|Content in B · fixed|Local geometry|Coordination',
'S5':'Gain on 32 probes|Gain on 512 probes|Alignment versus sham|Alignment specificity',
'S6':'Behaviour|Readability|Coordination|Generic shift versus model|Mismatched versus model|Zero change versus model'}
titles['S7']='Rule updating|Discrimination|Propagation|Propagation by mouse'
def line(a,h=False):
 (a.axvline if h else a.axhline)(0,color=S,lw=.6,dashes=(2,2),zorder=0)
def key(a,labels,cols,marks=None,y=1.025):
 marks=marks or ['o','s','^','D','v']
 h=[Line2D([],[],marker=m,ms=4,mec=D,mew=.36,mfc=c,ls='') for m,c in zip(marks,cols)]
 a.legend(h,labels,loc='lower center',bbox_to_anchor=(.5,y),ncol=len(h),fontsize=6.45,frameon=False,handlelength=.9,handletextpad=.28,columnspacing=.89,borderaxespad=0,borderpad=0)
def ci(a,x,y,l,h,c,mark='o',vert=False):
 a.plot([x,x] if vert else [l,h],[l,h] if vert else [y,y],color=c,lw=1.45,zorder=3)
 a.plot(x,y,mark,ms=4.35,mfc=c,mew=.43,mec=D if c in [G,T,S] else 'white',zorder=4)
def forest(a,d,k):
 labs=list(d.label.unique());gs=list(d.group.unique());colors=[B,G]
 if k in ['F4j','S6d','S6e','S6f']:colors=[B,S]
 if k in ['F4i','S5c','S5d']:colors=[T,B]
 if k in ['F4e','F4f','S5a','S5b','S4h']:colors=[G,B] if k not in ['F4f','S4h'] else [G,T]
 if len(gs)>1:key(a,[{'Image':'Image features','Shuffle':'Shuffled','32':'32 probes','512':'512 probes','Accuracy':'Behaviour','Local':'Local removal','A':'Module A','B':'Module B'}.get(g,g) for g in gs],colors)
 if 'GRU mem' in labs:labs=['GRU mem','RNN mem','GRU acc','RNN acc']
 line(a,True)
 for j,r in d.iterrows():
  i=labs.index(r.label);g=gs.index(r.group);y=i+(g-.5)*.32 if len(gs)>1 and k not in ['F4j','S6d','S6e','S6f'] else i
  c=colors[g];mk='os'[g]
  if k in ('F3b','F3f','F3g'):
   c=C[i];mk=M[i]
   if k!='F3b':
    a.scatter([r['seed_'+str(t)] for t in range(1000,1010)],y+np.linspace(-.23,.23,10),s=6,ec='none',color=c,alpha=.67)
  if k=='F3j':c=[B,S][i]
  if k=='F1g':c=[G,B,T,S,S,D][i]
  if k in ['F2c','F2e','F2f','F2h','F4h','S2a','S2b','S2c','S2d','S2f']:c=[G,B,T,B][i]
  if k=='F4h':c=[S,B,B,G][i]
  if k.startswith('S4') and k[-1] in 'abcdef': c=[G,B,S,B,G,G][ord(k[-1])-97]
  scale=1000 if k=='S6c' else 1
  if 'lo' in d:ci(a,r.value*scale,y,r.lo*scale,r.hi*scale,c,mk)
  else:
   a.plot([0,r.value],[y,y],lw=2,color=T);a.plot(r.value,y,'o',mfc=B,mec='white',mew=.45,ms=4)
 yy={'Unmatched':'Original','No dose':'Unadjusted','Dose':'+ Dose','All':'All (8)','Attainable':'Matched (7)','mem':'Mem','acc':'Acc','Opened':'Open'}
 a.set_yticks(range(len(labs)),[yy.get(q,q) for q in labs])
 a.spines['left'].set_visible(False);a.tick_params(axis='y',length=0)
 a.set_ylim(len(labs)-.47,-.53);a.margins(x=.085)
 lab={'F1b':'MSE reduction (×1,000)','F1d':'Same − best (Δr)','F1g':'Same − other (Δr)','F2c':'Iso − awake (Hz)','F2e':'Baseline change (Hz)','F2f':'Iso − reference (pp)','F2h':'Log loss reduction','F3b':'Task geometry change (Δρ)','F3f':'Trained − untrained (Δρ)','F3g':'Final − initial (Δρ)','F3j':'Accuracy gain (pp)','F4e':'Cut − intact (pp)','F4f':'Change in coordination','F4h':'GRU memory (pp)','F4i':'Linear − cut (pp)','F4j':'Zero − model error (pp)','S1i':'Same − other (Δr)','S2d':'Scaled error reduction','S2e':'Anaesthetised − awake','S2f':'Iso − awake (Hz)','S4g':'Similarity change (Δr)','S4h':'Change in coordination','S5c':'Alignment − sham (pp)','S5d':'Gain under cut − intact (pp)','S6c':'Coordination change (×1,000)'}
 a.set_xlabel(lab.get(k,{'S2':'Rate change (Hz)','S4':'Cut − intact (pp)','S5':'Readout − cut (pp)','S6':'Control − model error (pp)' if k[-1] in 'def' else 'Change (pp)'}.get(k[:2],'Change')))
 if k in ['S4a','S4b','S4c','S4d','S4e','S4f']:a.set_xlim(-50,6);a.set_xticks([-45,-30,-15,0])
 if k in ['S5a','S5b']:a.set_xlim(-12,46)
 if k in ['S2a','S2b']:a.set_xlim(-5.8,5.8)
 if k in ['F3f','F3g']:a.set_xlim(-.52,1.05);a.set_xticks([-.4,0,.4,.8])
def paired(a,d,k):
 labs=list(d.label.unique());gs=list(d.group.unique());n=len(gs);ticks=[];ticklabs=[]
 for i,g in enumerate(gs):
  p=d[d.group==g].pivot(columns='label',values='value',index='subject')[labs]
  xs=np.arange(len(labs),dtype=float)
  colors=[B,G,T,B]
  if n==2:
   xs=xs+i*2.95
   a.text(xs.mean(),1.045,{'A':'Module A','B':'Module B','Refit':'Refitted'}.get(g,g),ha='center',transform=a.get_xaxis_transform(),fontsize=6.8)
  if k=='F3e':xs=np.array([i-.22,i+.22]);colors=[S,B]
  if k.startswith('S3'):colors=[C[ops.index(g)]]*3
  if k=='F4g':colors=[G,S,T,B]
  for row in p.to_numpy():
   a.plot(xs,row,color=S,lw=.5,alpha=.53,zorder=1)
  a.plot(xs,p.mean(),color=D,lw=1,zorder=3)
  for t,x in enumerate(xs):
   a.scatter([x]*len(p),p.iloc[:,t],s=5,edgecolor='none',c=colors[t],alpha=.8,zorder=2)
   a.plot(x,p.mean().iloc[t],'D',ms=4.65,mec=D,mew=.45,mfc=colors[t],zorder=4)
  ticks.extend(xs);ticklabs.extend(labs)
 a.margins(x=.13,y=.15)
 if k=='F3e':
  a.set_xticks(range(5),gs);key(a,['Untrained','Trained'],[S,B],['D','D']);a.set_ylabel('Similarity (ρ)');line(a)
 else:
  a.set_xticks(ticks,ticklabs)
  a.set_ylabel('Prediction (r)' if k=='F1e' else 'Similarity (ρ)' if k.startswith('S3') else 'Decoding (%)' if k in ['F4c','F4d'] else 'Accuracy (%)')
  if k=='F1e':line(a)
  if k.startswith('S3'):a.set_ylim(-.22,1.05);line(a)
  if k.startswith('F4'):a.set_ylim(0,103);a.set_yticks([0,25,50,75,100])
def units(a,k,d):
 line(a,True)
 if k in ('S7a','S7c'):
  r=d.iloc[0]
  a.plot(r.original,0,'o',ms=4.4,mfc=S,mec=D,mew=.4)
  a.plot(r.full,1,'s',ms=4.4,mfc=B,mec=D,mew=.4)
  ci(a,r['median'],2,r.draw_lo,r.draw_hi,T,'D')
  a.set_yticks(range(3),['Original','All units','Resampled'])
  a.set_ylim(2.5,-.5)
  if k=='S7a':a.set_xlim(-.84,.06);a.set_xticks([-.8,-.6,-.4,-.2,0])
  else:a.set_xlim(-2.93,1.44);a.set_xticks([-2,-1,0,1])
 elif k=='S7b':
  key(a,['Best','Mean','Resampled'],[B,G,T],['s','o','D'],y=1.01)
  for j,r in d.iterrows():
   a.plot(r.full,j-.22,'s',mfc=B,ms=3.7,mec=D,mew=.35)
   a.plot(r.vs_mean,j-.22,'o',mfc=G,ms=3.7,mec=D,mew=.35)
   ci(a,r['median'],j+.23,r.draw_lo,r.draw_hi,T,'D')
  a.set_yticks(range(len(d)),d.label);a.set_ylim(len(d)-.4,-.65);a.set_xlim(-.165,max(.1,d.vs_mean.max()+.02))
 else:
  a.hlines(range(len(d)),0,d.delta,color=S,lw=.75)
  a.scatter(d.delta,range(len(d)),s=16,marker='s',color=B,ec=D,lw=.35,zorder=3)
  a.set_yticks(range(len(d)),d.label);a.set_ylim(len(d)-.4,-.6)
  a.set_xlim(-20,2.5);a.set_xticks([-20,-15,-10,-5,0])
 a.spines['left'].set_visible(False);a.tick_params(axis='y',length=0)
 a.set_xlabel({'S7a':'Same − best (Δr)','S7b':'Same − alternative (Δr)'}.get(k,'Scaled error reduction (ΔC)'))

def draw(a,k):
 d=src(k)
 if k.startswith('S7'):return units(a,k,d)
 labs=list(d.label.unique());gs=list(d.group.unique())
 if k=='S3f':
  line(a,True)
  for i,g in enumerate(ops):
   x=d.loc[d.group==g].sort_values('value')
   for j,row in enumerate(x.itertuples()):
    a.scatter(row.value,i+(j-4.5)*.065,marker='o',s=12,zorder=4,
     facecolor=C[i] if row.same_score else 'white',edgecolor=D if row.same_score else S,lw=.52)
  a.set_xlim(-.72,.72);a.set_ylim(4.6,-.6);a.set_yticks(range(5),ops);a.set_xticks([-.6,-.3,0,.3,.6])
  a.spines['left'].set_visible(False);a.tick_params(axis='y',length=0)
  a.set_xlabel('Final − early (Δρ)')
  key(a,['Same score','Changed'],[D,'white'],['o','o'])
 elif k in ['F1e','F3e','F4b','F4c','F4d','F4g'] or k.startswith('S3'):paired(a,d,k)
 elif k in ['F1c','F1i','F1j','F2g','F2i','S1g','S1h']:
  line(a)
  for i,r in d.iterrows():
   cc= B if k.startswith('S1') or i==0 else S
   if k in ['F1j','S1g']:cc=G
   ci(a,i,r.value,r.lo,r.hi,cc,'D' if len(d)==1 else 'o',True)
   if len(d)==1:
    a.annotate(('%+.2f' if k=='F1i' else '%+.3f')%r.value,(i,r.value),xytext=(7,0),textcoords='offset points',va='center',fontsize=7.2)
  if k.startswith('S1'):
   a.set_ylim(-.52,.16);a.set_xlabel('Stimulus strength')
  a.set_xticks(range(len(d)),{'F1i':['Delay − chance'],'F1j':['Same − best'],'F2i':['MOs → LD'],'S1g':['0.15','0.35','0.70','1.00'],'S1h':['0.15','0.35','0.70','1.00']}.get(k,labs))
  a.set_xlim(-.58,len(d)-.42);a.margins(y=.13)
  a.set_ylabel({'F1c':'Correlation (r)','F1i':'Accuracy gain (pp)','F1j':'Prediction (Δr)','F2g':'Slow fraction change (pp)','F2i':'Scaled error reduction'}.get(k,'Same − other (Δr)'))
 elif k in ['F1f','S1b','S1c','S1d','S1e','S1f']:
  x=np.arange(1,len(d)+1)
  if k=='S1f':
   a.axhline(d.value.mean(),ls='--',lw=.7,color=S);a.plot(x,d.value,'o-',c=B,lw=.75,ms=3.6)
  else:a.bar(x,d.value,color=np.where(d.value>0,B,G),width=.78,ec=D,lw=.4);line(a)
  a.set_xticks([1,len(d)//2,len(d)]);a.set_xlabel('Participant' if len(d)==10 else 'Omitted mouse rank' if k=='S1f' else 'Mouse rank')
  a.set_ylabel('Same − selected (Δr)' if k=='F1f' else 'MSE reduction (×1,000)' if len(d)==10 else 'Mean difference (Δr)' if k=='S1f' else 'Prediction (r)')
  if k in ['S1b','S1c']:a.set_ylim(-.55,1.74)
  if k in ['S1d','S1e']:a.set_ylim(-.18,.68)
 elif k=='S1a':
  x=d[d.kind=='unit'].value
  a.scatter(range(1,len(x)+1),x,c=B,s=7);a.axhline(x.mean(),c=G,lw=1.3);a.set_xlabel('Wild-type record');a.set_ylabel('Repeatability')
 elif k in ['F1h','F2b','F2d']:
  n=len(gs);cols=[B,T,G] if k=='F1h' else [B,G,T]
  if n>1:key(a,gs,cols[:n])
  for i,g in enumerate(gs):
   a.bar(np.arange(len(labs))+(i-(n-1)/2)*.76/n,d[d.group==g].set_index('label').loc[labs].value,width=.70/n,color=cols if n==1 else cols[i],ec=D,lw=.42)
  a.set_xticks(range(len(labs)),labs);a.set_ylabel('Prediction (r)' if k=='F1h' else 'Firing rate (Hz)')
  if k=='F1h':line(a)
  else:a.set_ylim(0,6.2)
 elif k=='F2j':
  x=np.arange(500)
  a.scatter(x%25,19-x//25,marker='s',s=5.7,color=np.repeat([B,G,T,S],d.value.astype(int)),lw=0)
  a.set_aspect('equal');a.axis('off');a.set_xlim(-.7,24.7);a.set_ylim(-.7,19.7)
  key(a,['Cut','Loss','Del.','Mix'],[B,G,T,S],['s']*4)
 elif k in ['F3c','F3d','F3h','F3i']:
  for j,g in enumerate(ops):
   q=d[d.group==g]
   if k=='F3i':a.scatter(q.accuracy,q.value,c=C[j],marker=M[j],s=15,alpha=.82,lw=.3,ec=D)
   else:
    y=q.groupby('label',sort=False).value.mean()
    a.plot(range(3),y,color=C[j],marker=M[j],ms=4,lw=1.3,mec=D,mew=.28);a.set_xticks(range(3),y.index)
  a.set_ylabel({'F3h':'Trained similarity (ρ)','F3c':'Accuracy (%)','F3d':'Task geometry (ρ)','F3i':'Trained similarity (ρ)'}[k])
  if k=='F3i':a.set_xlabel('Final accuracy (%)')
  if k=='F3c':a.set_ylim(0,107);a.set_yticks([0,25,50,75,100])
  if k=='F3h':a.set_ylim(-.07,1.03);line(a)
  a.margins(x=.12,y=.12)
 else:forest(a,d,k)
 for ax in (a.xaxis,a.yaxis):
  if isinstance(ax.get_major_locator(),AutoLocator):ax.set_major_locator(MaxNLocator(nbins=4,min_n_ticks=2))
def figure(code):
 main=code.startswith('F')
 W=180
 if main:
  image=Image.open('concepts/'+code+'a.png')
  top=180*image.height/image.width+2
  if code=='F3':top+=6
 else:top=2
 cols={'F3':[3,3,3],'S2':[3,3],'S3':[3,3],'S4':[3,3,2],'S5':[2,2],'S7':[2,2],'S6':[3,3]}.get(code,[3,3,3])
 rh=59 if code=="S7" else 48 if main else 55 if len(cols)==3 else 67
 H=top+rh*len(cols)+1
 fig=plt.figure(figsize=(W/25.4,H/25.4))
 if main:
  a=fig.add_axes([0,1-180*image.height/image.width/H,1,180*image.height/image.width/H]);a.imshow(image,interpolation='none');a.axis('off')
  if code=='F4':
   # Full-dose disruption blocks A to B and B to A. Complete the vector connector.
   from matplotlib.patches import Polygon
   assert image.size==(1647,387)
   a.add_patch(Polygon([(423.5,205),(437.8,197.4),(437.8,212.6)],closed=True,
                       facecolor='black',linewidth=0,zorder=5,antialiased=True))
 if code=='F3':
  a=fig.add_axes([0,1-(top-1)/H,1,4/H]);a.axis('off')
  key(a,['Accumulation','Updating','Maintenance','Discrimination','Action selection'],C,M,0)
 idx=0
 for row,ncol in enumerate(cols):
  for col in range(ncol):
   k=code+chr(97+idx+int(main));title=titles[code].split('|')[idx];idx+=1
   y=top+rh*row;w=180/ncol;x=w*col
   fig.text((x+1)/W,1-y/H,k[-1],fontsize=10.4,weight='bold',va='top')
   fig.text((x+6.5)/W,1-(y+.45)/H,title,fontsize=8.3,weight='bold',va='top')
   legend=k in ['S3f','F1b','F1h','F2b','F2j','F3e','F4c','F4d','F4e','F4f','F4i','F4j','S4g','S4h','S5a','S5b','S5c','S5d','S6d','S6e','S6f']
   ml=14
   if k in ['F1d','F1b','F3b','F3f','F3g','F4j','S6d','S6e','S6f','F3j','S1i','F4f']:ml=11
   if k in ['F1g','F2c','F2e','F2f','F2h','F4e','F4i','S2a','S2b','S2c','S2d','S2e','S2f'] or code in ['S4','S5']:ml=17
   if k in ['F4h','S6a','S6b','S6c']:ml=19
   if k=='F2j':ml=4
   if code=="S7":ml=20 if k=="S7a" or k=="S7c" else 15
   t=13 if legend or k=="S7b" else 8
   a=fig.add_axes([(x+ml)/W,1-(y+rh-11)/H,(w-ml-4)/W,(rh-11-t)/H]);draw(a,k)
 f=Path('../Main' if main else '../Supplement')/code
 f.parent.mkdir(exist_ok=True)
 if not proof:
  fig.savefig(str(f)+'.pdf');fig.savefig(str(f)+'.svg');fig.savefig(str(f)+'.png',dpi=600)
 else:fig.savefig(str(f)+'_proof.png',dpi=122)
 plt.close(fig)
if __name__=='__main__':
 for code in titles:figure(code)
 if not proof:
  for cat in ['Main','Supplement']:
   pdf=fitz.open()
   for p in sorted(Path('../'+cat).glob('*.pdf')):pdf.insert_pdf(fitz.open(p))
   pdf.save('../NMAS_Main_Figures(1).pdf' if cat=='Main' else '../NMAS_Supplement_Figures.pdf',garbage=4,deflate=True)
