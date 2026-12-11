"""MOV19 Week 5: leakage-safe past lead track records and budget channel tests.

Input: data/{films,cast,history_films,history_cast}.csv (private, never committed).
Definition: 'prior hit' = a film in the top-200-year history list, ranked
1-200, in which the focal actor was billed top-three, released in [t-5y,t).
Main focal lead = billing_order == 0 of the current film.
Five-fold OOF R^2, same random splits across specifications within each decade.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

CPI = {1990:130.658,1991:136.192,1992:140.317,1993:144.458,1994:148.225,
1995:152.383,1996:156.850,1997:160.517,1998:163.008,1999:166.575,
2000:172.200,2001:177.067,2002:179.875,2003:183.958,2004:188.883,
2005:195.292,2006:201.592,2007:207.342,2008:215.303,2009:214.537,
2010:218.056,2011:224.939,2012:229.594,2013:232.957,2014:236.736,
2015:237.017,2016:240.007,2017:245.120,2018:251.107,2019:255.657,
2020:258.811,2021:270.970,2022:292.655,2023:304.702,2024:313.689}

def build(root):
    p = root/'data'
    films=pd.read_csv(p/'films.csv')
    cast=pd.read_csv(p/'cast.csv')
    hist=pd.read_csv(p/'history_films.csv')
    hc=pd.read_csv(p/'history_cast.csv')
    assert films.tmdb_id.is_unique and hist.tmdb_id.is_unique
    assert not cast.duplicated(['tmdb_id','actor_id']).any()
    # History contains five duplicate actor/film credits (one has billing orders 0 and 1).
    # Retain the actor's lowest billing order; do not double-count a film.
    hc=hc.sort_values('billing_order').drop_duplicates(['tmdb_id','actor_id'],keep='first')
    assert not hc.duplicated(['tmdb_id','actor_id']).any()
    for d in (films,hist):
        d['date']=pd.to_datetime(d.release_date,errors='coerce')
    assert films.date.notna().all() and hist.date.notna().all(), 'No missing release dates allowed'
    leaders=cast.loc[cast.billing_order==0,['tmdb_id','actor_id','actor_name']]
    assert leaders.tmdb_id.is_unique
    assert leaders.tmdb_id.nunique()==len(films), 'Every target movie should have one lead'
    films=films.merge(leaders,on='tmdb_id',validate='one_to_one')
    hc=hc.loc[hc.billing_order<3,['tmdb_id','actor_id','billing_order']]
    prior=hc.merge(hist[['tmdb_id','date','revenue_rank_in_year','franchise_installment']],on='tmdb_id',validate='many_to_one')
    prior=prior[(prior.revenue_rank_in_year>=1)&(prior.revenue_rank_in_year<=200)]
    byactor={a: g.sort_values('date') for a,g in prior.groupby('actor_id')}
    records=[]
    for row in films.itertuples(index=False):
        history=byactor.get(row.actor_id)
        if history is None: recent=prior.iloc[:0]
        else:
            lo=row.date-pd.DateOffset(years=5)
            recent=history.loc[(history.date>=lo)&(history.date<row.date)&(history.tmdb_id!=row.tmdb_id)]
        ranks=recent.revenue_rank_in_year.to_numpy(dtype=float)
        records.append((int(len(ranks)>0),len(ranks),min(ranks) if len(ranks) else np.nan,
                        float(np.mean(ranks)) if len(ranks) else np.nan,
                        (1/ranks).sum() if len(ranks) else 0.0,
                        int((recent.franchise_installment==1).sum()),
                        int((recent.franchise_installment==0).sum())))
    cols=['proven_lead','prior_hits_5y','best_prior_rank_5y','mean_prior_rank_5y',
          'prior_inverse_rank_sum_5y','prior_franchise_hits_5y','prior_original_hits_5y']
    film_hist=pd.concat([films.reset_index(drop=True),pd.DataFrame(records,columns=cols)],axis=1)
    film_hist['is_original']=film_hist.franchise_id.isna().astype(int)
    film_hist['cpi_u_annual']=film_hist.year.map(CPI)
    assert film_hist.cpi_u_annual.notna().all()
    film_hist['budget_2024_usd']=film_hist.budget_usd*313.689/film_hist.cpi_u_annual
    film_hist['log_budget_2024']=np.log(film_hist.budget_2024_usd)
    # Rank is 1 (highest) to 200. A continuous monotone 0..1 evidence score.
    # Zero for actors with no previously qualifying film; higher is better.
    film_hist['best_prior_rank_score']=np.where(film_hist.proven_lead==1,
            (201-film_hist.best_prior_rank_5y.fillna(201))/200,0.0)
    # Audit: prior ranks and dates for a small sample can be written separately
    # without embedding actor identities in repository source.
    return film_hist
