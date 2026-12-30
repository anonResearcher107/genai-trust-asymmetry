"""Full-sample statistics for the revised Results and Appendices.
Input: restricted completed_2023.csv and completed_2026.csv from models.py.
Output: aggregate-only CSVs. Never commit the completed files.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from prepare_data import RISKS

K=50; N={2023:202,2026:290}

def pool(q,u,df):
    q=np.asarray(q);u=np.asarray(u)
    W=u.mean(axis=0); B=q.var(axis=0,ddof=1)*(1+1/len(q)); T=W+B
    f=B/np.maximum(T,1e-20)
    old=(len(q)-1)/np.maximum(f,1e-12)**2
    obs=df*(df+1)/(df+3)*(1-f)
    nu=1/(1/old+1/obs)
    m=q.mean(axis=0); e=t.ppf(.975,nu)*np.sqrt(T)
    return np.stack((m,m-e,m+e),axis=-1)

def sample_stats(gs,fn):
    x=[np.asarray(fn(g),float) for g in gs]
    return np.array([a.mean() for a in x]),np.array([a.var(ddof=1)/len(a) for a in x]),min(map(len,x))-1

def summ(gs,fn):return pool(*sample_stats(gs,fn))

def unpack(x):return dict(zip(['estimate','low','high'],np.asarray(x,float)))

P,O=np.mgrid[1:6,1:6]; GAP=P-O

def metrics(a):
    f=a/a.sum((-2,-1),keepdims=True)
    r=lambda v:(f*v).sum((-2,-1))
    u=r(GAP!=0); favor=r(GAP>0)/u; pos=r(np.maximum(GAP,0))/r(GAP>0); neg=r(np.maximum(-GAP,0))/r(GAP<0)
    tie=r(GAP==0); exp=(f.sum(-1)*f.sum(-2)).sum(-1)
    return dict(u=u,r=favor,a=pos,b=neg,m=r(GAP)/u,g=r(GAP),tie=tie,
                abs=r(abs(GAP)),low=r((GAP==0)&(P<=2)),mid=r((GAP==0)&(P==3)),
                high=r((GAP==0)&(P>=4)),big=r(GAP>=2),one=r(GAP==1),expected=exp,excess=tie-exp)

def split(a,b):
    x,y=metrics(a),metrics(b)
    av=lambda k:(x[k]+y[k])/2; d=lambda k:y[k]-x[k]
    return np.stack([av('m')*d('u'),av('u')*(av('a')+av('b'))*d('r'),av('u')*av('r')*d('a'),-av('u')*(1-av('r'))*d('b'),d('g'),av('u')*d('m')],axis=-1)

def agreement(a,b):
    m1,m2=metrics(a),metrics(b)
    return np.stack([m1['expected'],m2['expected'],m1['excess'],m2['excess'],m2['excess']-m1['excess']],axis=-1)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--completed-dir',type=Path,required=True);ap.add_argument('--tables',type=Path,required=True);args=ap.parse_args()
    root=args.tables; root.mkdir(parents=True,exist_ok=True)
    def save(name,rows):pd.DataFrame(rows).to_csv(root/f'{name}.csv',index=False,float_format='%.12g')
    G={y:[g.copy() for _,g in pd.read_csv(args.completed_dir/f'completed_{y}.csv').groupby('draw')] for y in N}
    for y,gs in G.items():
        assert len(gs)==K and all(len(g)==N[y] and not g.isna().any().any() for g in gs)
    matrices={y:np.array([np.bincount((g.trust_ai-1)*5+g.trust_content-1,minlength=25).reshape(5,5) for g in gs]) for y,gs in G.items()}
    pairs=[]; met=[]; gaps=[];
    for y,a in matrices.items():
        for p,o,n in zip(P.ravel(),O.ravel(),a.mean(0).ravel()):pairs.append(dict(year=y,personal=p,content=o,mean_count=n,proportion=n/N[y]))
        for k,v in metrics(a).items():met.append(dict(year=y,metric=k,estimate=v.mean()))
        for k in range(-4,5):gaps.append(dict(year=y,gap=k,proportion=a[:,GAP==k].sum(1).mean()/N[y]))
    save('full_pairs',pairs);save('full_pair_components',met);save('full_gap_distribution',gaps)
    # Full-sample symmetric decomposition and marginal-adjusted agreement.
    rng=np.random.default_rng(20261229);qs=[];vs=[];aq=[];av=[]
    for a,b in zip(matrices[2023],matrices[2026]):
        qs.append(split(a,b));boot=[rng.multinomial(m.sum(),m.ravel()/m.sum(),size=2000).reshape(-1,5,5) for m in (a,b)]
        vs.append(split(*boot).var(axis=0,ddof=1));aq.append(agreement(a,b));av.append(agreement(*boot).var(axis=0,ddof=1))
    sp=pool(qs,vs,201);assert np.isclose(sp[:4,0].sum(),sp[4,0]);assert np.isclose(sp[1:4,0].sum(),sp[5,0])
    save('full_decomposition',[dict(metric=k,**unpack(v)) for k,v in zip(['frequency','direction','size_positive','size_negative','total','net_size'],sp)])
    save('full_agreement',[dict(metric=k,**unpack(v)) for k,v in zip(['expected_2023','expected_2026','excess_2023','excess_2026','difference_excess'],pool(aq,av,201))])
    # Additional scalar descriptions, including cross-wave intervals used in Table 2.
    funs={'mean_trust':lambda g:(g.trust_ai+g.trust_content)/2,'abs_gap':lambda g:abs(g.trust_ai-g.trust_content),'large_gap':lambda g:(g.trust_ai-g.trust_content)>=2,'equal_low':lambda g:(g.trust_ai==g.trust_content)&(g.trust_ai<=2),'equal_mid':lambda g:(g.trust_ai==3)&(g.trust_content==3),'equal_high':lambda g:(g.trust_ai==g.trust_content)&(g.trust_ai>=4),'direction':lambda g:(g.loc[g.trust_ai!=g.trust_content,'trust_ai']>g.loc[g.trust_ai!=g.trust_content,'trust_content'])}
    rows=[]
    for k,fn in funs.items():
        a,b=[sample_stats(gs,fn) for gs in G.values()]
        for y,s in zip(N,(a,b)):rows.append(dict(year=y,metric=k,**unpack(pool(*s))))
        rows.append(dict(year='difference',metric=k,**unpack(pool(b[0]-a[0],a[1]+b[1],201))))
    save('full_additional_descriptives',rows)
    ordinal=[];effects=[];profile=[];reli=[];items=[]
    for y,gs in G.items():
        for k in range(2,6):
            v=summ(gs,lambda g:(g.trust_ai>=k).astype(int)-(g.trust_content>=k).astype(int))
            ordinal.append(dict(year=y,threshold=k,personal=np.mean([(g.trust_ai>=k).mean() for g in gs]),content=np.mean([(g.trust_content>=k).mean() for g in gs]),difference=v[0],low=v[1],high=v[2]))
        ds=np.array([(g.trust_ai-g.trust_content).mean()/(g.trust_ai-g.trust_content).std(ddof=1) for g in gs]);effects.append(dict(year=y,mean_dz=ds.mean(),min_dz=ds.min(),max_dz=ds.max()))
        for c in ['age','usage']:
            for k in sorted(pd.concat([g[c] for g in gs]).unique()):profile.append(dict(year=y,field=c,code=k,proportion=np.mean([(g[c]==k).mean() for g in gs])))
        for name,cols in [('interest',['excitement','enthusiasm','curiosity'])]+([('concern',RISKS)] if y==2026 else []):
            val=[]
            for g in gs:
                x=g[cols].values;j=len(cols);alpha=j/(j-1)*(1-x.var(0,ddof=1).sum()/x.sum(1).var(ddof=1));pc=np.linalg.eigvalsh(np.corrcoef(x.T))[-1]/j;val.append([alpha,pc])
            v=np.array(val);reli.append(dict(year=y,construct=name,n=N[y],items=len(cols),alpha=v[:,0].mean(),alpha_min=v[:,0].min(),alpha_max=v[:,0].max(),pc1=v[:,1].mean(),pc1_min=v[:,1].min(),pc1_max=v[:,1].max()))
            for c in cols:items.append(dict(year=y,item=c,**unpack(summ(gs,lambda g:g[c]))))
    save('full_ordinal',ordinal);save('full_effect_sizes',effects);save('full_profile',profile);save('full_reliability',reli);save('full_item_means',items)
    gs=G[2026];groups=[]
    for kind,l,mask in [('openness','Low',lambda g:g.transparency<=2),('openness','Middle',lambda g:g.transparency==3),('openness','High',lambda g:g.transparency>=4),('usage','Daily',lambda g:g.usage==4),('usage','Other',lambda g:g.usage<4)]:
        sub=[g.loc[mask(g)] for g in gs];n=np.mean([len(g) for g in sub]);share=n/N[2026]
        for name,fn in [('personal',lambda g:g.trust_ai),('content',lambda g:g.trust_content),('gap',lambda g:g.trust_ai-g.trust_content),('access',lambda g:g.access)]:groups.append(dict(year=2026,group_type=kind,group=l,mean_n=n,share=share,metric=name,**unpack(summ(sub,fn))))
    save('full_subgroups',groups)
    save('full_recall_joint',[dict(use_direction=i,trust_direction=j,**unpack(summ(gs,lambda g:(np.sign(g.use_growth)==i)&(np.sign(g.trust_change)==j)))) for i in [-1,0,1] for j in [-1,0,1]])
    save('full_recall_conditional',[dict(metric='no_trust_gain_among_increased_users',**unpack(summ([g[g.use_growth>0] for g in gs],lambda g:g.trust_change<=0)))])
    save('full_unaided_direction',[dict(direction=k,**unpack(summ(gs,lambda g:np.sign(g.trust_nonai-g.trust_content)==k))) for k in [-1,0,1]])
    missing=pd.read_csv(root/'missing.csv');rows=[]
    for y,m in missing.groupby('year'):
        total=m.N.sum();absent=m.missing.sum();rows.append(dict(year=y,n=N[y],fields=len(m),cells=total,recorded=total-absent,imputed=absent,imputed_fraction=absent/total))
    save('imputation_summary',rows)
    c=pd.read_csv(root/'prediction.csv');rows=[]
    for k,h in c.groupby('model'):
        for metric in ['auc','brier']:
            z=h[metric];rows.append(dict(model=k,metric=metric,mean=z.mean(),sd=z.std(ddof=1),min=z.min(),max=z.max(),repeats=len(z)))
    save('cv_summary',rows)
    a=c.pivot(index='repeat',columns='model',values=['auc','brier']);rows=[]
    for m,b in [('level','base'),('gap','level'),('open','level'),('full','open')]:
        for metric in ['auc','brier']:
            d=a[metric][m]-a[metric][b];rows.append(dict(candidate=m,reference=b,metric=metric,mean_difference=d.mean(),sd_difference=d.std(ddof=1)))
    save('cv_incremental',rows)
    print('Supplementary aggregate tables generated.')

if __name__=='__main__':main()
