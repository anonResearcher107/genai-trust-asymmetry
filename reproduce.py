#!/usr/bin/env python3
"""One-command reproduction. Defaults to public, aggregate-only reproduction."""
from pathlib import Path
import argparse, os, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode',choices=['public','full'],default='public')
    p.add_argument('--data-dir',type=Path,default=HERE/'data'/'restricted',help='Directory containing coded_2023.csv and coded_2026.csv (full mode only).')
    p.add_argument('--output',type=Path,default=HERE/'build',help='New or existing build folder; do not use the reference folder.')
    p.add_argument('--skip-figures',action='store_true',help='Run the numerical pipeline only.')
    a=p.parse_args();out=a.output.resolve();ref=HERE/'reference'/'tables'
    if HERE/'reference'==out or HERE/'reference' in out.parents:raise SystemExit('Choose an output outside reference/.')
    tables=out/'tables';tables.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy();env['REPRO_TABLES']=str(tables);env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1';env['MKL_NUM_THREADS']='1'
    def run(script,*args):subprocess.run([sys.executable,str(HERE/'scripts'/script),*map(str,args)],env=env,check=True,cwd=HERE)
    if a.mode=='public':
        for path in ref.glob('*.csv'):shutil.copy2(path,tables/path.name)
        print('Public mode: regenerate observed-pair and access checks from deposited aggregate counts; use deposited model and imputation summaries for the remaining outputs.',flush=True)
    else:
        for year in (2023,2026):
            if not (a.data_dir/f'coded_{year}.csv').is_file():raise SystemExit('Full mode requires the restricted coded datasets. See data/README.md.')
        print('Full mode: re-impute, refit all models and produce new aggregate outputs. Individual draws remain in the private build subfolder.',flush=True)
    run('patterns.py')
    if a.mode=='full':
        run('models.py',a.data_dir.resolve(),out/'private')
        run('supplement.py','--completed-dir',out/'private','--tables',tables)
    run('checks.py')
    run('verify.py','--tables',tables,'--reference',ref)
    run('render_tables.py','--tables',tables,'--output',out/'latex_tables')
    if not a.skip_figures:
        run('figures.py','--tables',tables,'--output',out/'figures')
        run('framework.py','--output',out/'figures')
    print(f'Finished. Aggregate outputs: {tables}. Private data must not be committed.')
if __name__=='__main__':main()
