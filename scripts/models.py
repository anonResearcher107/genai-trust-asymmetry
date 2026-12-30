"""Refit the paper using the restricted coded records.
python models.py CODED_DATA_DIR PRIVATE_OUTPUT_DIR
Never publish individual draws without approval.
"""
import os
for lib in ['OPENBLAS','OMP','MKL']: os.environ[lib+'_NUM_THREADS']='1'
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit
from patterns import A,B,save,out
root=Path(sys.argv[1])
private=Path(sys.argv[2])
private.mkdir(parents=True,exist_ok=True)
from prepare_data import CORE as core, EXTRA as extra, RISKS as risks, N
feel=['fear','doubt','excitement','enthusiasm','curiosity']
coded={y:pd.read_csv(root/f'coded_{y}.csv') for y in (2023,2026)}
def read(w):
    z=coded[w]
    fields=core+(extra if w==2026 else [])
    expected=fields+['access_category']+(['auxiliary_match'] if w==2023 else [])
    if list(z.columns)!=expected or len(z)!=N[w]:raise ValueError(f'Unexpected schema for {w}')
    d=z[fields].astype(float)
    limits={**{k:(1,4 if w==2023 else 5) for k in feel},
            'age':(1,4 if w==2023 else 6),'usage':(0,2 if w==2023 else 4),
            'trust_ai':(1,5),'trust_content':(1,5),'access':(0,1),
            **{k:(1,5) for k in risks+['transparency','trust_nonai']},
            'use_growth':(-2,2),'trust_change':(-2,2)}
    for k in fields:
        v=d[k].dropna();lo,hi=limits[k]
        if not (v.between(lo,hi).all() and (v%1==0).all()):raise ValueError(f'Invalid code: {w} {k}')
    np.testing.assert_array_equal(pd.crosstab(d.trust_ai,d.trust_content).to_numpy(), A if w==2023 else B)
    np.testing.assert_equal(z.access_category.eq('yes').astype(float).where(z.access_category.notna()).values,d.access.values)
    from patterns import access
    a=access[access.year==w].iloc[0]
    for k in ['yes','no','conditional','unsure','other']:
        assert (z.access_category==k).sum()==(0 if pd.isna(a[k]) else a[k])
    assert z.access_category.isna().sum()==a['missing']
    return d
def draws(d,rng,number=50):
    # Independent chains, PMM type 1, 5 nearest neighbors. Random tie-breaking.
    none=d.isna().all(axis=1).values
    if none.any():
        assert len(d)==202 and none.sum()==1
        aux=coded[2023].auxiliary_match.to_numpy()
        assert aux[none][0]==1
        match=np.flatnonzero(aux[~none]==1)
        assert len(match)==11
    data=d.values[~none]; m=np.isnan(data)
    for rep in range(number):
        y=data.copy()
        for j in np.flatnonzero(m.any(axis=0)):
            y[m[:,j],j]=rng.choice(y[~m[:,j],j],m[:,j].sum())
        for sweep in range(10):
            for j in rng.permutation(np.flatnonzero(m.any(axis=0))):
                obs=~m[:,j]
                x=np.column_stack([np.ones(len(y)),np.delete(y,j,axis=1)])
                X=x[obs]; Y=y[obs,j]
                V=np.linalg.inv(X.T@X)
                beta=V@(X.T@Y); err=Y-X@beta
                b=beta+np.linalg.cholesky(V)@rng.normal(size=len(beta))*np.sqrt(err@err/rng.chisquare(len(X)-len(beta)))
                dist=abs(x[~obs]@b[:,None]-(X@beta)[None,:])
                dist+=rng.uniform(0,1e-10,size=dist.shape)
                donor=np.argpartition(dist,4,axis=1)[:,:5]
                y[~obs,j]=Y[donor[np.arange(sum(~obs)),rng.integers(5,size=sum(~obs))]]
        a=d.copy()
        a.loc[~none,:]=y
        if none.any():a.loc[none,:]=y[rng.choice(match,size=sum(none))]
        assert not a.isna().any().any()
        np.testing.assert_array_equal(a.values[~d.isna().values],d.values[~d.isna().values])
        yield a
def alpha(matrix):
    k=matrix.shape[1]
    return k/(k-1)*(1-matrix.var(axis=0,ddof=1).sum()/matrix.sum(axis=1).var(ddof=1))
def features(d,extension):
    z=lambda s:(s-s.mean())/s.std()
    pos=d[feel[2:]].mean(axis=1)
    f=pd.DataFrame(dict(intercept=np.ones(len(d)),age=z(d.age),usage=z(d.usage),positive=z(pos),
              fear=z(d.fear),doubt=z(d.doubt),personal=d.trust_ai,content=d.trust_content,
              average=(d.trust_ai+d.trust_content)/2,gap=d.trust_ai-d.trust_content,yes=d.access))
    if extension:
        f['unaided']=d.trust_nonai
        f['premium']=d.trust_nonai-d.trust_content
        f['concern']=z(d[risks].mean(axis=1));f['openness']=z(d.transparency)
    return f
base=['intercept','age','usage','positive','fear','doubt']
def estimate(X,y,logit):
    if logit:
        b=np.zeros(X.shape[1])
        for step in range(80):
            p=expit(X@b); h=X.T@((p*(1-p))[:,None]*X)
            delta=np.linalg.solve(h,X.T@(y-p));b+=delta
            if np.max(abs(delta))<1e-9:break
        else: raise ArithmeticError('logistic convergence')
        inv=np.linalg.inv(h); r=y-p
        fit=1-(np.logaddexp(0,X@b)-y*(X@b)).sum()/(-len(y)*np.mean(y*np.log(y.mean())+(1-y)*np.log(1-y.mean())))
    else:
        inv=np.linalg.inv(X.T@X);b=inv@X.T@y;r=y-X@b
        fit=1-r@r/((y-y.mean())@(y-y.mean()))
        r=r/(1-np.sum((X@inv)*X,axis=1))
    score=inv@(X.T*r)
    return b,score@score.T,fit
def pool(b,v,df):
    m=len(b); W=np.mean(v,axis=0); U=(1+1/m)*np.var(b,ddof=1,axis=0) if m>1 else np.zeros_like(W)
    T=W+U
    frac=U/np.maximum(T,1e-20)
    old=(m-1)/np.maximum(frac,1e-12)**2 if m>1 else np.inf
    obs=df*(df+1)/(df+3)*(1-frac) if m>1 else np.full_like(frac,df)
    deg=1/(1/old+1/obs)
    beta=np.mean(b,axis=0);se=np.sqrt(T)
    delta=stats.t.ppf(.975,deg)*se
    return np.array([beta,se,beta-delta,beta+delta,2*stats.t.sf(abs(beta)/se,deg),deg,frac])
keys=['estimate','se','low','high','p','df','between_share']
def describe(d):
    gap=d.trust_ai-d.trust_content
    v=dict(personal=d.trust_ai,content=d.trust_content,gap=gap,tie=(gap==0),above=(gap>0),below=(gap<0),yes=d.access)
    if 'transparency' in d:
        v.update(nonai=d.trust_nonai,advantage=d.trust_nonai-d.trust_content,openness=d.transparency,
                 growth=(d.use_growth>0),gain=(d.trust_change>0),more_no_gain=((d.use_growth>0)&(d.trust_change<=0)),
                 concern=d[risks].mean(axis=1))
        v.update({r:(d[r]>=4) for r in risks})
    return pd.DataFrame(v,dtype=float)
models=[];descs=[];miss=[];reli=[];descraw={}
for year in [2023,2026]:
    dat=read(year);rng=np.random.default_rng(20261210+year)
    print(year,dat.isna().all(axis=1).sum(),dat.isna().sum().sum(),len(dat.dropna()))
    miss.extend([dict(year=year,item=j,missing=dat[j].isna().sum(),N=len(dat)) for j in dat])
    allsets=list(draws(dat,rng))
    if private:
        dat.isna().astype(int).rename_axis('row').to_csv(private/f'flags_{year}.csv')
        pd.concat(allsets,keys=range(1,len(allsets)+1),names=['draw','row']).reset_index().astype(int).to_csv(private/f'completed_{year}.csv',index=False)
    for block,items in [('positive',feel[2:])]+([('concern',risks)] if year==2026 else []):
        x=dat[items].dropna().values
        reli.append(dict(year=year,block=block,n=len(x),alpha=alpha(x),
          pc1=np.linalg.eigvalsh(np.corrcoef(x.T))[-1]/len(items),mi_alpha=np.mean([alpha(d[items].values) for d in allsets])))
    ds=[describe(d) for d in allsets]
    for j in ds[0]:
        vals=np.array([a[j].values for a in ds]);descraw[year,j]=vals
        est=pool(vals.mean(1),vals.var(1,ddof=1)/len(dat),len(dat)-1)
        descs.append(dict(year=year,item=j,**dict(zip(keys,est))))
    for extension in ([False,True] if year==2026 else [False]):
        covars=base+(['concern','openness'] if extension else [])
        for outcome in ['personal','content','gap','yes']+(['unaided','premium'] if extension else []):
            logit=outcome=='yes'
            Xnames=covars+(['average','gap'] if logit else [])
            fields=core[:4]+feel+(['access'] if logit else [])+(['transparency']+risks if extension else [])
            if outcome in ["unaided","premium"]:fields+=["trust_nonai"]
            cases=dat.dropna(subset=fields)
            for label,sets in [('MI',allsets),('CC',[cases])]:
                fs=[features(d,extension) for d in sets]
                res=[estimate(f[Xnames].values,f[outcome].values,logit) for f in fs]
                n=len(sets[0])
                pooled=pool([r[0] for r in res],[np.diag(r[1]) for r in res],n-len(Xnames))
                for term,vals in zip(Xnames,pooled.T):
                    models.append(dict(year=year,model='expanded' if extension else 'common',analysis=label,
                        outcome=outcome,n=n,fit=np.mean([r[2] for r in res]),term=term,**dict(zip(keys,vals))))
    if year==2026:
        # Prediction check uses only observed inputs, with fixed raw scales.
        from sklearn.model_selection import RepeatedStratifiedKFold
        from sklearn.metrics import roc_auc_score
        x=dat.dropna(subset=core+risks+['transparency'])
        f=features(x,True)
        # Standardization does not affect unpenalized predictions. Use raw scales explicitly.
        f['age']=x.age;f['usage']=x.usage;f['positive']=x[feel[2:]].mean(axis=1)
        f['concern']=x[risks].mean(axis=1);f['openness']=x.transparency
        f['fear']=x.fear;f['doubt']=x.doubt
        y=x.access.values
        rescv=[]
        for name,terms in [('constant',['intercept']),('base',base+['concern']),('level',base+['concern','average']),
               ('gap',base+['concern','average','gap']),('open',base+['concern','average','openness']),
               ('full',base+['concern','average','gap','openness'])]:
            X=f[terms].values;pred=np.empty(len(y))
            for i,(tr,te) in enumerate(RepeatedStratifiedKFold(n_splits=5,n_repeats=30,random_state=202623).split(X,y)):
                b=estimate(X[tr],y[tr],True)[0]
                pred[te]=expit(X[te]@b)
                if i%5==4:rescv.append(dict(model=name,repeat=i//5,n=len(y),auc=roc_auc_score(y,pred),brier=np.mean((pred-y)**2)))
        save(rescv,'prediction')
        # Exact recorded-response tables; no free text or prior-participation data.
        z=coded[2026]
        pd.crosstab(np.sign(dat.use_growth),np.sign(dat.trust_change)).to_csv(out/'change_observed.csv')
        pd.crosstab(dat.trust_content,dat.trust_nonai).to_csv(out/'unaided_observed.csv')
        pd.crosstab(dat.usage.eq(4).where(dat.usage.notna()),z.access_category.fillna('missing')).to_csv(out/'daily_access_observed.csv')
for term in ['personal','content','gap','tie','above','below','yes']:
    x,y=[descraw[yr,term] for yr in (2023,2026)]
    vx=x.var(1,ddof=1)/x.shape[1];vy=y.var(1,ddof=1)/y.shape[1]
    df=(vx.mean()+vy.mean())**2/(vx.mean()**2/201+vy.mean()**2/289)
    est=pool(y.mean(1)-x.mean(1),vx+vy,df)
    descs.append(dict(year='difference',item=term,**dict(zip(keys,est))))
save(models,'models');save(descs,'descriptives');save(miss,'missing');save(reli,'consistency')

