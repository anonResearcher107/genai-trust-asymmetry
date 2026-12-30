from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from PIL import Image
import argparse
from supplement import metrics as met
ap=argparse.ArgumentParser(description='Rebuild the five revised manuscript figures from aggregate results.')
ap.add_argument('--tables',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args(); O=args.output; A=args.tables;O.mkdir(parents=True,exist_ok=True)
ns={2023:202,2026:290}
M=pd.read_csv(A/'models.csv'); E=pd.read_csv(A/'descriptives.csv'); E.year=E.year.astype(str)
ink='#172F47'; teal='#006F6B'; clay='#A44625'; blue='#315C9B'; gray='#526675'; grid='#D7E2EA'; light='#F2F6F8'
# Liberation Sans is a standard system font. Use DejaVu Sans as Matplotlib fallback.
mpl.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':10.2,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':ink,'xtick.color':gray,'ytick.color':ink,'text.color':ink,'axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white'})
P,Q=np.mgrid[1:6,1:6];gap=P-Q
pairs=pd.read_csv(A/'full_pairs.csv')
mat={y:pairs[pairs.year==y].sort_values(['personal','content']).mean_count.values.reshape(1,5,5) for y in ns}
sp=pd.read_csv(A/'full_decomposition.csv').set_index('metric').loc[['frequency','direction','size_positive','size_negative','total'],['estimate','low','high']].to_numpy()
sub=pd.read_csv(A/'full_subgroups.csv')
def group(g,m):return sub[(sub.group==g)&(sub.metric==m)][['estimate','low','high']].iloc[0].to_numpy()
groupstats=[(g,sub[sub.group==g].mean_n.iloc[0],group(g,'personal'),group(g,'content'),group(g,'access')) for g in ['Low','Middle','High']]
# Plot helpers.
def save(fig,name):
 p=O/name; fig.savefig(p,dpi=600,facecolor='white',bbox_inches=None);plt.close(fig)
 im=Image.open(p); im.convert('RGB').save(p,dpi=(600,600),optimize=True)
def mix(c,a):return np.array(to_rgb(c))*a+np.ones(3)*(1-a)
def header(ax,title,subtitle=None):
 ax.set_title(title,loc='left',fontsize=12,pad=14)
 if subtitle:ax.text(0,1.015,subtitle,transform=ax.transAxes,color=gray,fontsize=9.4)
def est(y,term,out,model='common'):
 return M.query('year==@y and term==@term and outcome==@out and model==@model and analysis=="MI"').iloc[0]
def desc(y,it):return E[(E.year==str(y))&(E.item==it)].iloc[0]
def dots(ax,x,lo,hi,y,c,marker='o',ms=6.8):ax.errorbar(x,y,xerr=[[x-lo],[hi-x]],fmt=marker,color=c,mec='white',mew=.7,markersize=ms,capsize=2,elinewidth=1.5,zorder=3)
def base(ax):ax.grid(axis='x',color=grid,linewidth=.7);ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
# Fig 1: full-sample pair maps, common scale for cells, three-way stacked distribution below each.
fig=plt.figure(figsize=(7.1,4.65)); axes=fig.subplots(1,2);fig.subplots_adjust(left=.105,right=.98,top=.89,bottom=.28,wspace=.31)
for ax,(y,a) in zip(axes,mat.items()):
 f=a.mean(0)/ns[y]; ax.set_xlim(0,5);ax.set_ylim(0,5);ax.set_aspect('equal'); ax.set_xticks(np.arange(5)+.5,np.arange(1,6));ax.set_yticks(np.arange(5)+.5,np.arange(1,6));ax.tick_params(length=0);ax.set_xlabel('AI-content trust ($O$)');ax.set_ylabel('Personal AI trust ($P$)');ax.set_title(f'Wave {"I" if y==2023 else "II"}  ·  {y}  ($N={ns[y]}$)',fontsize=12,pad=11)
 for i in range(5):
  for j in range(5):
   v=f[i,j]; c=blue if i==j else teal if i>j else clay; shade=0.07+.90*np.sqrt(v/.29) if v else .025; shade=min(shade,.98); col=mix(c,shade);ax.add_patch(Rectangle((j+.025,i+.025),.95,.95,facecolor=col,linewidth=0)); ax.text(j+.5,i+.5,f'{100*v:.1f}' if v else '0',ha='center',va='center',fontsize=10,color='white' if np.dot(col,[.22,.7,.08])<.56 else ink,weight='bold' if v>=.025 else 'normal')
 # Summary strip inset positioned in figure coordinates, independent of axes.
 bb=ax.get_position(); st=fig.add_axes([bb.x0,.100,bb.width,.066]);st.set_xlim(0,1);st.set_ylim(0,1);st.axis('off');left=0
 for v,c in [(f[gap>0].sum(),teal),(f[gap==0].sum(),blue),(f[gap<0].sum(),clay)]:
  st.barh(.5,v,left=left,height=1,color=c,edgecolor='white',linewidth=.6);st.text(left+v/2,.5,f'{100*v:.1f}%',ha='center',va='center',fontsize=9 if v>.15 else 7.7,color='white',weight='bold');left+=v
fig.legend(handles=[Rectangle((0,0),1,1,color=c,label=s) for c,s in [(teal,'Personal higher'),(blue,'Equal ratings'),(clay,'Content higher')]],loc='lower center',bbox_to_anchor=(.5,.008),ncol=3,frameon=False,fontsize=10);save(fig,'Results_Trust_Pairs.png')
# Fig 2: equal-rating profile and decomposed gap.
fig=plt.figure(figsize=(7.1,4.45));ax1=fig.add_axes([.16,.60,.79,.27]);ax2=fig.add_axes([.32,.11,.56,.34]);fig.text(.03,.94,'A  Equal ratings by trust level',weight='bold',size=12);fig.text(.03,.49,'B  Contributions to the cross-wave difference',weight='bold',size=12)
for j,(y,a) in enumerate(mat.items()):
 vals=[met(a)[i].mean()*100 for i in ('low','mid','high')];left=0
 for v,c in zip(vals,['#8DA7C1',blue,teal]):ax1.barh(j,v,height=.48,left=left,color=c,edgecolor='white');ax1.text(left+v/2,j,f'{v:.1f}%',ha='center',va='center',color='white' if c!='#8DA7C1' else ink,weight='bold',fontsize=9.5);left+=v
 ax1.text(left+1,j,f'{left:.1f}% total',va='center',fontsize=10,weight='bold')
ax1.set_yticks([0,1],['2023','2026']);ax1.invert_yaxis();ax1.set_xlim(0,69);ax1.set_xticks([]);ax1.tick_params(length=0);ax1.legend(handles=[Rectangle((0,0),1,1,color=c,label=s) for c,s in [('#8DA7C1','Both 1–2'),(blue,'Both 3'),(teal,'Both 4–5')]],loc='lower left',bbox_to_anchor=(0,-.24),frameon=False,ncol=3,fontsize=9.5,columnspacing=1.4)
ys=np.arange(5);labs=['Frequency of unequal ratings','Direction of unequal ratings','Magnitude: personal higher','Magnitude: content higher','Overall difference'];base(ax2);ax2.axvline(0,color=gray,lw=1);ax2.set_xlim(-.52,.14);ax2.set_xticks([-.5,-.4,-.3,-.2,-.1,0,.1]);ax2.set_yticks(ys,labs);ax2.invert_yaxis();ax2.set_ylim(4.65,-.65);ax2.axhspan(3.55,4.55,color=light,zorder=0)
for j,(x,lo,hi) in enumerate(sp):dots(ax2,x,lo,hi,j,ink if j==4 else teal,'D' if j==4 else 'o');ax2.text(.152,j,f'{x:+.3f}',ha='left',va='center',fontsize=9.4,weight='bold',color=ink if j==4 else teal)
ax2.set_xlabel('Contribution to mean trust gap (rating points)');save(fig,'Results_Trust_Decomposition.png')
# Fig 3: comparative common coefficients + adjusted gap in extended spec.
fig=plt.figure(figsize=(7.1,5.25));a1=fig.add_axes([.18,.48,.32,.40]);a2=fig.add_axes([.59,.48,.36,.40]);a3=fig.add_axes([.23,.085,.71,.24]);fig.text(.03,.965,'A  Common predictors of personal and AI-content trust',weight='bold',size=12);fig.text(.03,.37,'B  Target-specific associations in Wave II',weight='bold',size=12)
terms=['usage','positive','doubt','fear','age'];labs=['AI use','Interest','Doubt','Fear','Age group']
for ax,y in zip((a1,a2),(2023,2026)):
 base(ax);ax.axvline(0,color=gray,lw=.9);ax.set_xlim(-.46,.42);ax.set_xticks([-.4,-.2,0,.2,.4]);ax.set_yticks(np.arange(5),labs if y==2023 else ['']*5);ax.set_ylim(4.65,-.65);ax.set_title(str(y)+f' ($N={ns[y]}$)',fontsize=11.2,pad=7)
 for k,term in enumerate(terms):
  for tag,c,mark,off in [('personal',teal,'o',-.15),('content',clay,'s',.15)]:
   r=est(y,term,tag);dots(ax,r.estimate,r.low,r.high,k+off,c,mark,6.6)
fig.legend(handles=[Line2D([0],[0],color=c,marker=m,label=s,lw=1.5) for c,m,s in [(teal,'o','Personal AI trust'),(clay,'s','AI-content trust')]],loc='center',bbox_to_anchor=(.60,.427),ncol=2,frameon=False,fontsize=9.7)
base(a3);a3.axvline(0,color=gray,lw=.9);a3.set_xlim(-.39,.33);a3.set_xticks([-.3,-.2,-.1,0,.1,.2,.3]);a3.set_yticks([0,1,2],['Doubt','Societal concern','Expected openness']);a3.set_ylim(2.6,-.6)
for k,term in enumerate(['doubt','concern','openness']):
 r=est(2026,term,'gap','expanded');dots(a3,r.estimate,r.low,r.high,k,blue,'D');
a3.set_xlabel('Adjusted coefficient (rating points per SD of predictor)');fig.text(.95,.345,'Trust gap, extended model',ha='right',fontsize=9.4,color=gray);save(fig,'Results_Trust_Associations.png')
# Fig 4: concern forest and trust by expected openness.
fig=plt.figure(figsize=(7.1,5.5));a1=fig.add_axes([.29,.50,.61,.41]);a2=fig.add_axes([.22,.135,.69,.23]);fig.text(.03,.965,'A  Societal concern in Wave II',weight='bold',size=12);fig.text(.03,.413,'B  Trust by expected openness about AI use',weight='bold',size=12)
risks=[('overdependence','Overdependence on AI'),('creativity_loss','Loss of creativity'),('security','Security risks'),('misinformation','Misinformation'),('ethical','Ethical misuse'),('privacy','Privacy risks'),('environment','Environmental impact'),('jobs','Employment disruption'),('bias','Bias or discrimination')];base(a1);a1.set_xlim(25,75);a1.set_xticks([30,40,50,60,70],[f'{x}%' for x in [30,40,50,60,70]]);a1.set_yticks(range(9),[r[1] for r in risks]);a1.set_ylim(8.65,-.65)
for k,(term,l) in enumerate(risks):
 r=desc(2026,term);dots(a1,r.estimate*100,r.low*100,r.high*100,k,teal);a1.text(75,k,f'{r.estimate*100:.1f}%',ha='left',va='center',fontsize=9.5,weight='bold')
base(a2);a2.set_xlim(2.3,4.10);a2.set_xticks([2.5,3,3.5,4]);a2.set_yticks(range(3),['Low (1–2)','Middle (3)','High (4–5)']);a2.set_ylim(2.65,-.65)
for k,(l,n,p,o,a) in enumerate(groupstats):
 a2.plot([o[0],p[0]],[k,k],color=gray,lw=1.2,zorder=1)
 a2.scatter([o[0],p[0]],[k,k],s=49,marker='o',color=[clay,teal],edgecolor='white',linewidth=.7,zorder=3)
 for x,c in [(o[0],clay),(p[0],teal)]:a2.text(x,k-.24,f'{x:.2f}',ha='center',va='center',fontsize=9.3,color=c,weight='bold')
a2.set_xlabel('Mean trust rating');fig.legend(handles=[Line2D([0],[0],marker='o',color=c,label=s,lw=0) for c,s in [(teal,'Personal AI trust'),(clay,'AI-content trust')]],loc='lower center',bbox_to_anchor=(.56,.002),ncol=2,frameon=False,fontsize=9.5);save(fig,'Results_Concern_Openness.png')
# Fig 5: pooled direct-access summary and change by openness, complete sample models.
fig=plt.figure(figsize=(7.1,3.75));a=fig.add_axes([.34,.14,.57,.77]);base(a);a.set_xlim(20,86);a.set_xticks([20,30,40,50,60,70,80],[f'{x}%' for x in range(20,81,10)]);a.set_ylim(6.7,-.8);a.axhspan(-.65,1.65,color=light,zorder=0);labels=['Wave I (2023)','Wave II (2026)','','Low expected openness','Middle expected openness','High expected openness','Daily or almost daily users'];a.set_yticks(range(7),labels); vals=[np.array([desc(y,'yes')[v] for v in ['estimate','low','high']]) for y in [2023,2026]] + [None]+[v[4] for v in groupstats]+[group('Daily','access')]
for j,v in enumerate(vals):
 if v is None:continue
 x,lo,hi=v*100;c=blue if j<2 else teal;dots(a,x,lo,hi,j,c,'D' if j<2 else 'o');a.text(86,j,f'{x:.1f}%',va='center',ha='left',color=c,weight='bold')
a.set_xlabel('Direct support for broad public access');fig.text(.03,.96,'Full-wave estimates and Wave II subgroups',fontsize=12,weight='bold');save(fig,'Results_Public_Access.png')
