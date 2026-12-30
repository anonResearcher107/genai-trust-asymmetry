"""Convert the two original response exports to minimal analytical CSVs.
Outputs are restricted respondent-level records, not public repository data.
Run locally with authorised original workbooks; no network calls.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

CORE = ['age','usage','trust_ai','trust_content','access','fear','doubt','excitement','enthusiasm','curiosity']
RISKS = 'privacy misinformation jobs bias security ethical creativity_loss overdependence environment'.split()
EXTRA = ['transparency','trust_nonai','use_growth','trust_change'] + RISKS
N = {2023:202, 2026:290}

def ordered(s, labels, start=1):
    s=s.astype('string').str.strip()
    v=s.map({k:j+start for j,k in enumerate(labels)})
    if not v.isna().equals(s.isna()):
        raise ValueError(f'Unexpected response option in {s.name!r}')
    return v

def access_categories(s, year):
    s=s.astype('string').str.strip().replace('',pd.NA)
    opts={'Yes':'yes','No':'no','Under conditions':'conditional',
          'Depends on the type of AI/tool':'conditional','Unsure':'unsure'}
    v=s.map(opts)
    if year==2023 and not v.isna().equals(s.isna()):
        raise ValueError('Unexpected Wave I access category')
    return v.mask(v.isna() & s.notna(),'other')

def questionnaire(year, df):
    """Use exact response-export column positions, checked by question-header keywords."""
    expected={2023:{0:'Timestamp',1:'age-range',3:'used any AI',5:'trust AI tools',7:'results',9:'available to everyone',11:'Fear',12:'Excitement',13:'Doubt',16:'Enthusiasm',18:'Curiosity',21:'benefit',22:'harm'},2026:{0:'Timestamp',1:'Consent Statement',2:'age-group',5:'frequently',8:'changed over',9:'trust AI-generated',10:'others\' content',11:'without AI',12:'transparent',13:'trust in generative',14:'broadly available',16:'Fear',17:'Excitement',18:'Doubt',20:'Enthusiasm',22:'Curiosity',27:'Privacy',28:'Misinformation',29:'Job displacement',30:'Bias',31:'Security',32:'Ethical',33:'creativity',34:'Overdependence',35:'Environmental'}}[year]
    for i,needle in expected.items():
        if needle.lower() not in str(df.columns[i]).lower():
            raise ValueError(f'Unexpected header at column {i} for {year}: {df.columns[i]!r}')
    q=lambda i:df.iloc[:,i]
    z=pd.DataFrame(index=df.index)
    if year==2023:
        df=df.loc[q(0).notna()].reset_index(drop=True);z=pd.DataFrame(index=df.index)
        z['age']=ordered(q(1),['15-25','26-40','41-60','Above 60'])
        z['usage']=q(3).map({'No':0,'I am not familiar with OpenAI':0,'Just for playing around':1,'Yes':2})
        assert z.usage.isna().equals(q(3).isna())
        z['trust_ai']=pd.to_numeric(q(5)); z['trust_content']=pd.to_numeric(q(7))
        z['access_category']=access_categories(q(9),year)
        labs=['Strongly disagree','Somewhat disagree','Somewhat agree','Strongly agree']
        for k,i in zip(['fear','doubt','excitement','enthusiasm','curiosity'],[11,13,12,16,18]):z[k]=ordered(q(i),labs)
    else:
        assert q(1).eq('Yes').all(), 'Review Wave II consent before analysis.'
        z['age']=ordered(q(2),['15-24','25-34','35-44','45-54','55-64','65 or older'])
        z['usage']=q(5).map({'Never':0,'I am not familiar with generative AI tools':0,'Rarely':1,'Occasionally':2,'Weekly':3,'Daily or almost daily':4})
        assert z.usage.isna().equals(q(5).isna())
        for k,i in zip(['trust_ai','trust_content','trust_nonai','transparency'],[9,10,11,12]):z[k]=pd.to_numeric(q(i))
        z['access_category']=access_categories(q(14),year)
        labs=['Strongly disagree','Somewhat disagree','Neutral','Somewhat agree','Strongly agree']
        for k,i in zip(['fear','doubt','excitement','enthusiasm','curiosity'],[16,18,17,20,22]):z[k]=ordered(q(i),labs)
        for k,i in [('use_growth',8),('trust_change',13)]:z[k]=ordered(q(i),['Significantly decreased','Somewhat decreased','Stayed about the same','Somewhat increased','Significantly increased'],-2)
        for k,i in zip(RISKS,range(27,36)):z[k]=ordered(q(i),['Not concerned at all','Slightly concerned','Moderately concerned','Very concerned','Extremely concerned'])
    z['access']=z.access_category.eq('yes').astype(float).where(z.access_category.notna())
    if year==2023:
        none=z[CORE].isna().all(axis=1)
        assert none.sum()==1
        # Retain only the match-set indicator, not the underlying auxiliary answers.
        z['auxiliary_match']=((q(21)==q(21)[none].iloc[0]) & (q(22)==q(22)[none].iloc[0])).astype(int)
        assert z.auxiliary_match.sum()==12
    fields=CORE+(EXTRA if year==2026 else [])
    assert len(z)==N[year]
    for f in fields:
        z[f]=z[f].astype('Int64')
    return z[fields+['access_category']+(['auxiliary_match'] if year==2023 else [])]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--wave1',required=True,type=Path);ap.add_argument('--wave2',required=True,type=Path)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    for y,p in [(2023,args.wave1),(2026,args.wave2)]:
        d=questionnaire(y,pd.read_excel(p));d.to_csv(args.output/f'coded_{y}.csv',index=False)
        print(f'{y}: {len(d)} profiles; analytical cells absent before imputation: {d[CORE+(EXTRA if y==2026 else [])].isna().sum().sum()}')
if __name__=='__main__':main()
