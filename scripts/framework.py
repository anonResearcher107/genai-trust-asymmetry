from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Circle, Rectangle
import matplotlib as mpl
import sys
import argparse
ap=argparse.ArgumentParser(description='Draw conceptual RTCM figure, not a statistical data plot.')
ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args();ROOT=args.output;ROOT.mkdir(parents=True,exist_ok=True)
ink='#172F47'; blue='#315C9B'; teal='#006F6B'; clay='#A44625'
gray='#44596A'; edge='#567083'; faint='#CBDAE4'; pale='#F1F5F8'; white='#FFFFFF'
W,H=500,374
mpl.rcParams.update({'font.family':'Liberation Sans','mathtext.fontset':'stix','axes.unicode_minus':True,'figure.facecolor':'white','savefig.facecolor':'white','text.antialiased':True})
fig=plt.figure(figsize=(W/72,H/72),dpi=144)
ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,W),ylim=(H,0));ax.axis('off')
texts=[]
def txt(x,y,s,size=10.4,c=ink,b=False,hal='center',rot=0):
    t=ax.text(x,y,s,ha=hal,va='center',fontsize=size,color=c,fontweight='bold' if b else 'normal',linespacing=1.19,rotation=rot,zorder=6)
    texts.append(t)
def box(x,y,w,h,fc,ec,rad=4,lw=.86):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={rad}',edgecolor=ec,linewidth=lw,facecolor=fc,zorder=2))
def path(points,c=edge,w=1.04,dash=False):
    ax.plot(*zip(*points),color=c,linewidth=w,linestyle=(0,(4,2.7)) if dash else '-',solid_joinstyle='round',solid_capstyle='round',zorder=3)
def line(x,y,a,b,c=edge,w=1.04,dash=False):path([(x,y),(a,b)],c,w,dash)
def arrow(x,y,a,b):
    line(x,y,a,b-5,blue,1.3)
    ax.add_patch(Polygon([(a-3,b-6.3),(a+3,b-6.3),(a,b)],closed=True,facecolor=blue,edgecolor='none',zorder=5))
def dot(x,y,c=edge):ax.add_patch(Circle((x,y),radius=2.3,facecolor=c,edgecolor='none',zorder=4))
def headbar(x,y,w,c):
    ax.add_patch(Rectangle((x+4,y-.25),w-8,2.3,edgecolor='none',facecolor=c,zorder=4))
xl,xr=117,355
mid=236
box(3,3,466,63,pale,'#94AABC')
line(255,11,255,58,'#B3C5D1',.8)
txt(129,17,'Predictors in both surveys',11.7,ink,True)
txt(129,40,'AI use, interest, fear and doubt\nAge group as a control',10.4,gray)
txt(362,17,'Additional predictors in 2026',11.5,ink,True)
txt(362,40,'Societal concerns and\nexpected openness about AI use',10.4,gray)
line(mid,66,mid,80)
path([(xl,95),(xl,80),(xr,80),(xr,95)])
dot(mid,80)
path([(469,34.5),(492,34.5),(492,311),(424,311)],gray,.96,True)
txt(483.5,173,'Adjustment for the same predictors',9.5,gray,False,'center',90)
for x,c,bg,sym,title,detail in [(xl,teal,'#EEF7F5','P','Personal AI trust','Trust in AI assistance\nwith one’s own tasks'),(xr,clay,'#FDF3EE','O','Trust in others’ work','Trust in content others\ncreated with AI assistance')]:
    left=x-114
    box(left,95,228,70,bg,c,4,1)
    headbar(left,95,228,c)
    txt(left+29,122,'$'+sym+'_i$',19,c)
    txt(left+29,143,'1–5',9.4,c,True)
    line(left+54,107,left+54,153,c,.58)
    txt(left+141,114,title,11.45,c,True)
    txt(left+141,139,detail,10.15,ink)
path([(xl,165),(xl,179),(xr,179),(xr,165)],blue,1.25)
dot(mid,179,blue)
arrow(mid,179,mid,195)
box(3,195,466,65,white,'#8DA7C1',4,.92)
line(mid,204,mid,251,faint,.91)
txt(xl,209,'Mean trust',11.7,blue,True)
txt(xr,209,'AI trust gap',11.7,blue,True)
txt(xl,230,r'$M_i=(P_i+O_i)/2$',15.3)
txt(xr,230,r'$D_i=P_i-O_i$',15.3)
txt(xl,249,'Overall level of trust',9.65,gray)
txt(xr,249,'Positive values favor personal assistance',9.65,gray)
line(mid,260,mid,282)
box(48,282,376,58,ink,ink,4,.9)
txt(236,299,'Support for broad public access to AI',12.15,white,True)
txt(236,322,'Direct yes (1) or another substantive response (0)',10.5,white)
line(3,351,469,351,faint,.7)
line(8,363,29,363,edge,1)
txt(35,363,'Statistical association',9.55,gray,False,'left')
line(159,363,177,363,blue,1.25)
ax.add_patch(Polygon([(176,360.2),(176,365.8),(182,363)],closed=True,facecolor=blue,edgecolor='none',zorder=5))
txt(188,363,'Calculated from both ratings',9.55,gray,False,'left')
line(338,363,359,363,gray,1.0,True)
txt(365,363,'Covariate adjustment',9.55,gray,False,'left')
fig.canvas.draw()
rend=fig.canvas.get_renderer()
bounds=[t.get_window_extent(rend).transformed(ax.transData.inverted()) for t in texts]
for i,r in enumerate(bounds):
    if min(r.x0,r.x1)<0 or max(r.x0,r.x1)>W:print('outside',texts[i].get_text())
    for j in range(i):
        if r.overlaps(bounds[j]): print('overlap',texts[i].get_text(),texts[j].get_text())
fig.savefig(ROOT/'Figure_1_RTCM.png',dpi=600,metadata={'Title':'Reflexive Trust Calibration Model','Software':'Matplotlib'})
