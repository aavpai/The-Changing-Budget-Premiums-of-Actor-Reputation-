"""MOV19 Nov 25 revised-plan continuous hit record and two-order decomposition.
No source data are embedded. Requires 2026-11-25 v2 data/ folder.
"""
from pathlib import Path
import re,unicodedata
import numpy as np
import pandas as pd
import os
P=Path(os.environ['MOV19_DATA_ROOT'])/'data'
O=Path(os.environ.get('MOV19_OUTPUT_DIR',str(Path(__file__).resolve().parents[2]/'results'/'reproduced')));O.mkdir(exist_ok=True)
GENRES=None

def norm_name(s):
    if pd.isna(s): return ''
    s=unicodedata.normalize('NFKD',str(s));s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+','',s.casefold())

def make_wiki():
    films=pd.read_csv(P/'wiki_films.csv');cast=pd.read_csv(P/'wiki_cast.csv')
    films['imdb_id']=films.imdb_id.astype('string')
    # Use Wikipedia years and top-200 gross ranks, matching prior specified independent-source definition
    hits=films[films.gross_usd.gt(0)].sort_values(['list_year','gross_usd','page_title'],ascending=[True,False,True]).copy()
    hits['rank']=hits.groupby('list_year').cumcount()+1
    hits=hits[hits['rank']<=200]
    cast=cast.sort_values('billing_order').drop_duplicates(['page_title','name'])
    cast['name_key']=cast.name.map(norm_name)
    lead=cast[cast.billing_order==0].drop_duplicates('page_title')[['page_title','name_key']]
    films=films.merge(lead,on='page_title',validate='one_to_one',how='left')
    hist=(cast[cast.billing_order<3].merge(hits[['page_title','list_year','rank']],on='page_title',validate='many_to_one',how='inner'))
    groups={k:v for k,v in hist.groupby('name_key')}
    rec=[]
    for r in films.itertuples(index=False):
        h=groups.get(r.name_key)
        if h is None: n=0;score=0.
        else:
            sub=h[(h.list_year>=r.list_year-5)&(h.list_year<r.list_year)]
            n=len(sub);score=float(((201-sub['rank'])/200).mean()) if n else 0.
        rec.append((int(n>0),n,np.log1p(n),score))
    films[['proven','hits','log_hits','rank_score']]=pd.DataFrame(rec,index=films.index)
    films['decade']=(films.list_year//10*10).astype(str)+'s'
    films=films[films.list_year.between(1990,2019)&(films.sequel==0)&films.name_key.notna()&films.budget_usd.gt(0)].copy()
    links=pd.read_csv(P/'imdb_links.csv')
    main=pd.read_csv(P/'films.csv')
    overlap=set(links.loc[links.tmdb_id.isin(main.loc[main.franchise_id.isna(),'tmdb_id']),'imdb_id'].dropna())
    return films,'list_year','primary_genre',overlap
