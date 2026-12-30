"""Verify aggregate table outputs and the key identities reported in the study."""
import argparse
from pathlib import Path
import numpy as np,pandas as pd
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--tables',required=True,type=Path);ap.add_argument('--reference',required=True,type=Path);a=ap.parse_args()
files=sorted(a.reference.glob('*.csv'))
for p in files:
    q=a.tables/p.name
    if not q.is_file():raise FileNotFoundError(q)
    x=pd.read_csv(q);y=pd.read_csv(p)
    pd.testing.assert_frame_equal(x,y,check_exact=False,atol=2e-8,rtol=2e-6,check_dtype=False)
M=pd.read_csv(a.tables/'models.csv').query('analysis=="MI"')
for y,n in [(2023,202),(2026,290)]:
    z=M[M.year==y];assert z.n.eq(n).all()
    for spec,g in z.groupby('model'):
        t=g[g.outcome.isin(['personal','content','gap'])].pivot(index='term',columns='outcome',values='estimate')
        np.testing.assert_allclose(t.personal-t.content,t.gap,atol=1e-8)
    p=pd.read_csv(a.tables/'full_pairs.csv').query('year==@y');assert len(p)==25;np.testing.assert_allclose(p.mean_count.sum(),n,atol=1e-8)
    np.testing.assert_allclose(p.proportion.sum(),1,atol=1e-8)
s=pd.read_csv(a.tables/'full_decomposition.csv').set_index('metric').estimate;np.testing.assert_allclose(s.loc[['frequency','direction','size_positive','size_negative']].sum(),s.total,atol=1e-8)
np.testing.assert_allclose(s.total,-.294598839194,atol=1e-8)
D=pd.read_csv(a.tables/'descriptives.csv');D.year=D.year.astype(str)
for y,p,o,g,yes in [('2023',3.395643564,2.732079208,.6635643564,.7289108911),('2026',3.337931034,2.968965517,.3689655172,.455862069)]:
    r=D[D.year==y].set_index('item').estimate
    np.testing.assert_allclose(r.loc[['personal','content','gap','yes']], [p,o,g,yes],atol=1e-8)
C=pd.read_csv(a.tables/'prediction.csv');assert C.n.eq(262).all() and len(C)==180 and C.groupby('model').repeat.nunique().eq(30).all()
print(f'PASS: {len(files)} reference CSVs and all primary numerical identities.')
