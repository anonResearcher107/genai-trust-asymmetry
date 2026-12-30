"""Additional descriptive checks and multiplicity calculations on the aggregate tables."""
from patterns import *
def holm(p):
    p=np.asarray(p); i=p.argsort()
    return np.minimum(1,np.maximum.accumulate((len(p)-np.arange(len(p)))*p[i]))[i.argsort()]
mod=pd.read_csv(out/'models.csv')
des=pd.read_csv(out/'descriptives.csv')
x=des.loc[(des.year=='difference')&des.item.isin(['personal','content','gap']),['item','p']].copy()
x['adj']=holm(x.p); x['family']='means'
y=mod.loc[(mod.model=='expanded')&(mod.analysis=='MI')&mod.term.isin(['openness','concern'])&mod.outcome.isin(['gap','yes'])].copy()
y['adj']=holm(y.p);y['family']='extension'
y['item']=y.outcome+' / '+y.term
multiplicity=pd.concat([x,y[x.columns]],ignore_index=True)
save(multiplicity,'holm');print(multiplicity)
