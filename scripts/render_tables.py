"""Produce self-contained booktabs LaTeX table snippets from aggregate CSVs."""
import argparse
from pathlib import Path
import pandas as pd,numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--tables',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(exist_ok=True,parents=True)
D=pd.read_csv(a.tables/'descriptives.csv');D.year=D.year.astype(str)
S=pd.read_csv(a.tables/'full_additional_descriptives.csv');S.year=S.year.astype(str)
M=pd.read_csv(a.tables/'models.csv');M=M[M.analysis=='MI']; C=pd.read_csv(a.tables/'cv_summary.csv')
def desc(df,term,y,col):return df[(df.item==term if 'item' in df else df.metric==term)&(df.year==str(y))].iloc[0][col]
def x(v,n=3):return f'{float(v):.{n}f}'
def trip(r,odds=False):
 if len(r)==0:return '---'
 v=r.iloc[0][['estimate','low','high']].to_numpy(float);v=np.exp(v) if odds else v
 return f'${x(v[0])}\\;[{x(v[1])},\\,{x(v[2])}]$'
def table(name,label,caption,cols,header,rows,note):
 data='\\begin{table}[pos=!htbp]\n\\caption{'+caption+'}\n\\label{'+label+'}\n\\centering\\small\n\\setlength{\\tabcolsep}{4pt}\n\\renewcommand{\\arraystretch}{1.15}\n\\begin{tabularx}{\\linewidth}{@{}X'+('r'*(cols-1))+'@{}}\n\\toprule\n'+' & '.join(header)+r' \\'+'\n\\midrule\n'+'\n'.join(' & '.join(row)+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabularx}\n\\par\\vspace{3pt}\\begin{minipage}{\\linewidth}\\footnotesize\\textit{Note.} '+note+'\\end{minipage}\n\\end{table}\n'
 (a.output/f'{name}.tex').write_text(data)
rows=[]
for label,term,df,proportion in [('Personal AI trust','personal',D,False),('AI-content trust','content',D,False),('Mean trust','mean_trust',S,False),('Trust gap','gap',D,False),('Absolute trust gap','abs_gap',S,False),('Personal trust higher','above',D,True),('Equal ratings','tie',D,True),('Content trust higher','below',D,True),('Personal trust higher by at least 2','large_gap',S,True),('Personal higher among unequal ratings','direction',S,True),('Equal high ratings','equal_high',S,True)]:
 f=100 if proportion else 1;n=1 if proportion else 3
 p=lambda year:x(f*desc(df,term,year,'estimate'),n)+(r'\%' if proportion else '')
 ci=' ['+x(f*desc(df,term,'difference','low'),n)+', '+x(f*desc(df,term,'difference','high'),n)+']'
 rows.append([label,p(2023),p(2026),x(f*desc(df,term,'difference','estimate'),n)+ci])
table('trust_summary','tab:generated_trust','Cross-wave trust dimensions and response patterns.',4,['Measure','Wave I ($N=202$)','Wave II ($N=290$)','Difference [95\\% CI]'],rows,'Differences are Wave II minus Wave I, in rating points or percentage points. Pooled over 50 completed datasets.')
terms={'intercept':'Intercept','age':'Age group','usage':'AI use','positive':'Interest','fear':'Fear','doubt':'Doubt','concern':'Societal concern','openness':'Expected openness','average':'Mean trust','gap':'Trust gap'}
for y,s in [(2023,'common'),(2026,'common'),(2026,'expanded')]:
 rows=[]
 for term,label in terms.items():
  cells=[M[(M.year==y)&(M.model==s)&(M.outcome==o)&(M.term==term)] for o in ['personal','content','gap']]
  if len(cells[0]):rows.append([label]+[trip(c) for c in cells])
 rows.append(['$R^2$']+[x(M[(M.year==y)&(M.model==s)&(M.outcome==o)].fit.iloc[0]) for o in ['personal','content','gap']])
 table(f'linear_{y}_{s}',f'tab:generated_linear_{y}_{s}',f'Linear trust models, {y} ({s} specification).',4,['Predictor','Personal','Content','Gap'],rows,'Pooled HC3 coefficients [95\\% CI]. Standardised predictors; trust ratings in points.')
rows=[]
for term,label in terms.items():
 cells=[M[(M.year==y)&(M.model==s)&(M.outcome=='yes')&(M.term==term)] for y,s in [(2023,'common'),(2026,'common'),(2026,'expanded')]]
 rows.append([label]+[trip(c,True) for c in cells])
table('public_access','tab:generated_access','Adjusted associations with direct support for public access.',4,['Predictor','2023 common','2026 common','2026 extended'],rows,'Odds ratios [95\\% CI] pooled on the log-odds scale.')
rows=[]
for m,label in [('constant','Baseline'),('base','Base specification'),('level','Base plus mean trust'),('gap','Base plus mean trust and gap'),('open','Base plus mean trust and openness'),('full','Full specification')]:
 rows.append([label]+[x(C[(C.model==m)&(C.metric==metric)].iloc[0]['mean'],4) for metric in ['auc','brier']])
table('cv_performance','tab:generated_cv','Repeated stratified cross-validation.',3,['Specification','AUC','Brier score'],rows,'Thirty repetitions of five-fold validation, using 262 complete observed response profiles.')
