"""Build leakage-safe prior five-year top-billed actor histories for MOV19 v2.
Input files stay private under data/. Outputs are generated locally.
"""
from pathlib import Path
import pandas as pd
import numpy as np

CPI={1990:130.658,1991:136.192,1992:140.317,1993:144.458,1994:148.225,
1995:152.383,1996:156.850,1997:160.517,1998:163.008,1999:166.575,
2000:172.200,2001:177.067,2002:179.875,2003:183.958,2004:188.883,
2005:195.292,2006:201.592,2007:207.342,2008:215.303,2009:214.537,
2010:218.056,2011:224.939,2012:229.594,2013:232.957,2014:236.736,
2015:237.017,2016:240.007,2017:245.120,2018:251.107,2019:255.657,
2020:258.811,2021:270.970,2022:292.655,2023:304.702,2024:313.689}

def build(root):
    p=Path(root)/'data'
    films=pd.read_csv(p/'films.csv')
    cast=pd.read_csv(p/'cast.csv')
    history=pd.read_csv(p/'history_films.csv')
    history_cast=pd.read_csv(p/'history_cast.csv')
    assert films.tmdb_id.is_unique and history.tmdb_id.is_unique
    assert not cast.duplicated(['tmdb_id','actor_id']).any()
    history_cast=(history_cast.sort_values('billing_order')
                 .drop_duplicates(['tmdb_id','actor_id'],keep='first'))
    for d in (films,history):
        d['date']=pd.to_datetime(d.release_date,errors='coerce')
        assert d.date.notna().all()
    leads=cast[cast.billing_order==0][['tmdb_id','actor_id','actor_name']]
    assert leads.tmdb_id.is_unique and len(leads)==len(films)
    films=films.merge(leads,on='tmdb_id',validate='one_to_one')
    prior=history_cast[history_cast.billing_order<3][['tmdb_id','actor_id','billing_order']].merge(
        history[['tmdb_id','date','revenue_rank_in_year','franchise_installment']],
        on='tmdb_id',validate='many_to_one')
    prior=prior[prior.revenue_rank_in_year.between(1,200)]
    actor_map={actor:g.sort_values('date') for actor,g in prior.groupby('actor_id')}
    rows=[]
    for row in films.itertuples(index=False):
        h=actor_map.get(row.actor_id)
        if h is None: recent=prior.iloc[:0]
        else:
            lo=row.date-pd.DateOffset(years=5)
            recent=h[(h.date>=lo)&(h.date<row.date)&(h.tmdb_id!=row.tmdb_id)]
        ranks=recent.revenue_rank_in_year.to_numpy(float)
        rows.append((int(len(ranks)>0),len(ranks),ranks.min() if len(ranks) else np.nan,
                     ranks.mean() if len(ranks) else np.nan,
                     float(np.sum(1/ranks)) if len(ranks) else 0.,
                     int((recent.franchise_installment==1).sum()),
                     int((recent.franchise_installment==0).sum())))
    columns=['proven_lead','prior_hits_5y','best_prior_rank_5y',
             'mean_prior_rank_5y','prior_inverse_rank_sum_5y',
             'prior_franchise_hits_5y','prior_original_hits_5y']
    result=pd.concat([films.reset_index(drop=True),
                      pd.DataFrame(rows,columns=columns)],axis=1)
    result['is_original']=result.franchise_id.isna().astype(int)
    result['cpi_u_annual']=result.year.map(CPI)
    assert result.cpi_u_annual.notna().all()
    result['budget_2024_usd']=result.budget_usd*313.689/result.cpi_u_annual
    result['log_budget_2024']=np.log(result.budget_2024_usd)
    result['best_prior_rank_score']=np.where(result.proven_lead==1,
         (201-result.best_prior_rank_5y.fillna(201))/200,0.)
    assert result.tmdb_id.is_unique and len(result)==5529
    assert (result.proven_lead==(result.prior_hits_5y>0).astype(int)).all()
    return result
