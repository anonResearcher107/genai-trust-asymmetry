"""Design-based arithmetic for the observed 5 by 5 cross-tabs. No respondent file needed."""
from pathlib import Path
import os
import numpy as np
from scipy import stats
import pandas as pd
folder=Path(__file__).resolve().parents[1]/'data'/'aggregate'
out=Path(os.environ.get('REPRO_TABLES',str(Path(__file__).resolve().parents[1]/'build'/'tables')))
out.mkdir(parents=True,exist_ok=True)
def save(x,f):
    pd.DataFrame(x).to_csv(out/(f+'.csv'),index=False,float_format='%.10g')
source=pd.read_csv(folder/'pairs.csv')
access=pd.read_csv(folder/'access.csv')
A,B=[source[source.year==y].iloc[:,2:].to_numpy(int) for y in (2023,2026)]
P,O=np.mgrid[1:6,1:6]
D=P-O
def metrics(a):
    f=a/a.sum((-2,-1),keepdims=True)
    def rate(m):return (f*m).sum((-2,-1))
    u=rate(D!=0)
    z=rate(D==0)
    side=rate(D>0)/u
    random_tie=(f.sum(-1)*f.sum(-2)).sum(-1)
    large=(D>=2)
    return dict(personal=rate(P),content=rate(O),gap=rate(D),absolute=rate(abs(D)),
        higher=rate(D>0),ties=z,lower=rate(D<0),unequal=u,favor=side,net=rate(D)/u,
        positive_size=rate(np.maximum(D,0))/rate(D>0),negative_size=rate(np.maximum(-D,0))/rate(D<0),
        mid=rate((D==0)&(P==3)),low=rate((D==0)&(P<3)),high=rate((D==0)&(P>3)),
        large=rate(large),one=rate(D==1),three=rate(D>=3),reverse=rate(D<=-2),
        alone_high=rate(P>=4),others_high=rate(O>=4),both_high=rate((P>=4)&(O>=4)),
        tie_if_random=random_tie,excess=z-random_tie,sign=rate(np.sign(D)),
        kappa=(z-random_tie)/(1-random_tie))
def split(u,v):
    # 2023 to 2026. A positive contribution indicates a larger mean gap in 2026.
    diff=lambda k:v[k]-u[k]
    avg=lambda k:(u[k]+v[k])/2
    freq=diff('unequal')*avg('net')
    net=diff('net')*avg('unequal')
    side=avg('unequal')*diff('favor')*(avg('positive_size')+avg('negative_size'))
    size_p=avg('unequal')*avg('favor')*diff('positive_size')
    size_o=-avg('unequal')*(1-avg('favor'))*diff('negative_size')
    np.testing.assert_allclose(freq+net,diff('gap'),atol=1e-12)
    np.testing.assert_allclose(side+size_p+size_o,net,atol=1e-12)
    return dict(frequency=freq,net_size=net,direction=side,size_positive=size_p,size_negative=size_o,total=diff('gap'))
def observed():
    rng=np.random.default_rng(116703)
    def sample(m):
        return rng.multinomial(m.sum(),m.flatten()/m.sum(),size=30000).reshape(-1,5,5)
    vals=[metrics(m) for m in [A,B]]
    boot=[metrics(sample(m)) for m in [A,B]]
    def summarise(k,p,x):
        lo,hi=np.quantile(x,[.025,.975])
        return dict(metric=k,estimate=p,low=lo,high=hi)
    ans=[]
    for k in vals[0]:
        for i,y in enumerate([2023,2026]):
            ans.append(dict(year=str(y),**summarise(k,vals[i][k],boot[i][k])))
        ans.append(dict(year='difference',**summarise(k,vals[1][k]-vals[0][k],boot[1][k]-boot[0][k])))
    save(ans,'observed_pairs')
    s=split(*vals); bs=split(*boot)
    save([summarise(k,s[k],bs[k]) for k in s],'decomposition')
    # Enumerate every response pair for the one record with both ratings missing.
    possible=np.eye(25,dtype=int).reshape(25,5,5)
    new=metrics(A+possible)
    bound=[]
    for k in new:
        x=vals[1][k]-new[k]
        bound.append(dict(metric=k,min_2023=new[k].min(),max_2023=new[k].max(),min_diff=x.min(),max_diff=x.max()))
    save(bound,'bounds')
    # Within-pair sign tests, raw sums, between-sample contrasts and ordinal robustness.
    tests=[]
    for m in [P,O,D,np.sign(D)]:
        a,b=[np.repeat(m.flatten(),q.flatten()) for q in (A,B)]
        t=stats.ttest_ind(b,a,equal_var=False)
        v=stats.mannwhitneyu(a,b,method='asymptotic',alternative='two-sided')
        ci=t.confidence_interval()
        tests.append(dict(metric=['personal','content','gap','direction'][len(tests)],delta=b.mean()-a.mean(),
            t=t.statistic,df=t.df,p=t.pvalue,lo=ci.low,hi=ci.high,mw_p=v.pvalue))
    save(tests,'observed_tests')
    sign=[]; bins=[]
    for y,m in zip([2023,2026],[A,B]):
        a=np.repeat(D.flatten(),m.flatten())
        sign.append(dict(year=y,n=len(a),positive=(a>0).sum(),negative=(a<0).sum(),
                        p=stats.binomtest((a>0).sum(),(a!=0).sum()).pvalue,
                        mean=a.mean(),sd=a.std(ddof=1),dz=a.mean()/a.std(ddof=1)))
        for k in range(2,6):
            bins.append(dict(year=y,threshold=k,personal=m[P>=k].sum()/m.sum(),
                           content=m[O>=k].sum()/m.sum(),delta=(m[P>=k].sum()-m[O>=k].sum())/m.sum()))
    save(sign,'observed_sign');save(bins,'observed_thresholds')
    acc=[]
    for row in access.itertuples():
        n=row.yes+row.no+row.conditional+np.nan_to_num(row.unsure)+row.other
        acc.append(dict(year=row.year,n=n,missing=row.missing,yes=row.yes/n,no=row.no/n,declared=row.yes/(row.yes+row.no),
                        other=(n-row.yes-row.no)/n,min_yes=row.yes/(n+row.missing),max_yes=(row.yes+row.missing)/(n+row.missing)))
    save(acc,'observed_access')
    print(pd.DataFrame(ans).round(4).to_string(index=False))
    print(pd.read_csv(out/'decomposition.csv'))
if __name__=='__main__':observed()
