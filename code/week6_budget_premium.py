"""MOV19 v2 Week 6: adjusted proven-lead log-budget premium.
Private data stay local. Requires Week 5 script in same code directory.
Run: OPENBLAS_NUM_THREADS=1 python code/week6_budget_premium.py --reps 400 --window-reps 200
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from week5_track_record_and_regressions import build

ROOT=Path(__file__).resolve().parents[1]

def design(df,genres):
    years=sorted(df.year.unique())
    x=np.column_stack([np.ones(len(df)),df.proven_lead.to_numpy(float),
        df[genres].to_numpy(float),
        (df.year.to_numpy()[:,None]==years[1:]).astype(float)])
    return x,df.log_budget_2024.to_numpy(float)

def beta(x,y,idx=None):
    if idx is not None: x=x[idx];y=y[idx]
    return float(np.linalg.lstsq(x,y,rcond=None)[0][1])

def run(reps=400,window_reps=200,seed=20261124):
    df=build(ROOT)
    df=df[df.decade.isin(['1990s','2000s','2010s'])].copy()
    assert np.isfinite(df.log_budget_2024).all()
    genres=[c for c in df if c.startswith('g_')]
    rng=np.random.default_rng(seed)
    rows=[]; samples=[]
    for status in ('original','franchise'):
        original=(status=='original')
        for decade in ('1990s','2000s','2010s'):
            part=df[(df.is_original==int(original))&(df.decade==decade)]
            x,y=design(part,genres)
            value=beta(x,y)
            rows.append(dict(sample=status,decade=decade,n=len(part),
                proven_n=int(part.proven_lead.sum()),
                unproven_n=int((part.proven_lead==0).sum()),
                premium_log_points=value,budget_multiple=float(np.exp(value))))
            for rep in range(reps):
                idx=rng.integers(len(part),size=len(part))
                samples.append(dict(sample=status,decade=decade,replicate=rep,
                    premium_log_points=beta(x,y,idx)))
    boot=pd.DataFrame(samples)
    changes=[]
    for status in ('original','franchise'):
        wide=boot[boot['sample']==status].pivot(index='replicate',columns='decade',values='premium_log_points')
        delta=wide['2010s']-wide['1990s']
        point={r['decade']:r['premium_log_points'] for r in rows if r['sample']==status}
        sd=delta.std(ddof=1)
        changes.append(dict(sample=status,n_reps=reps,
            change_log_points=point['2010s']-point['1990s'],
            bootstrap_mean=delta.mean(),bootstrap_sd=sd,
            ci_low=delta.quantile(.025),ci_high=delta.quantile(.975),
            fraction_positive=(delta>0).mean(),
            minimum_detectable_change_approx=2.8*sd))
    rolling=[]
    for status in ('original','franchise'):
        original=(status=='original')
        for year in range(1990,2018):
            part=df[(df.is_original==int(original)) & df.year.between(year,year+2)]
            x,y=design(part,genres)
            vals=np.array([beta(x,y,rng.integers(len(part),size=len(part)))
                           for _ in range(window_reps)])
            rolling.append(dict(sample=status,start_year=year,end_year=year+2,
                n=len(part),proven_n=int(part.proven_lead.sum()),
                unproven_n=int((part.proven_lead==0).sum()),
                premium_log_points=beta(x,y),ci_low=np.quantile(vals,.025),
                ci_high=np.quantile(vals,.975),bootstrap_reps=window_reps))
    out=ROOT/'output';out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'week6_budget_premium_decades.csv',index=False)
    boot.to_csv(out/'week6_budget_premium_bootstrap.csv',index=False)
    pd.DataFrame(changes).to_csv(out/'week6_budget_premium_change.csv',index=False)
    pd.DataFrame(rolling).to_csv(out/'week6_budget_premium_rolling.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print(pd.DataFrame(changes).to_string(index=False))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reps',type=int,default=400)
    p.add_argument('--window-reps',type=int,default=200)
    p.add_argument('--seed',type=int,default=20261124)
    a=p.parse_args();run(a.reps,a.window_reps,a.seed)
