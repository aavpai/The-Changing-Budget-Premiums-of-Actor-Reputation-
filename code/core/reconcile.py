from pathlib import Path
import sys, numpy as np, pandas as pd
import os
HERE=Path(__file__).resolve().parent
from MOV19_week5_track_record_and_regressions import build
P=Path(os.environ['MOV19_DATA_ROOT']); O=Path(os.environ.get('MOV19_OUTPUT_DIR',str(HERE.parent.parent/'results'/'reproduced'))); O.mkdir(parents=True,exist_ok=True); D=P/'data'
f=build(P);cast=pd.read_csv(D/'cast.csv'); cnt=cast.groupby('actor_id').tmdb_id.nunique(); cast['freq']=cast.actor_id.map(cnt)
qual=set(cast.loc[(cast.billing_order<10)&(cast.freq>=5),'tmdb_id']); f=f[f.tmdb_id.isin(qual)&f.franchise_id.isna()&f.year.between(1990,2019)&f.budget_usd.gt(0)].copy()
f['proven']=f.proven_lead;f['log_hits']=np.log1p(f.prior_hits_5y);f['rank_score']=np.where(f.proven.eq(1),(201-f.mean_prior_rank_5y.fillna(201))/200,0)
G=[c for c in f if c.startswith('g_')]
def getx(df,features,genre=G,year='year'):
 dummies=pd.get_dummies(df[year].astype(str),drop_first=True,dtype=float)
 gg=df[genre].astype(float) if isinstance(genre,list) else pd.get_dummies(df[genre].fillna('Other'),drop_first=True,dtype=float)
 return np.column_stack((np.ones(len(df)),df[features].to_numpy(float),gg.to_numpy(float),dummies.to_numpy(float)))
def fit(df,features,genre=G,year='year'):
 if len(df)<10:return np.array([np.nan]*len(features))
 return np.linalg.lstsq(getx(df,features,genre,year),np.log(df.budget_usd.to_numpy(float)),rcond=None)[0][1:len(features)+1]
def rows_for(frame,features,genre=G,year='year'):
 out=[]
 for decade in ['1990s','2000s','2010s']:
  d=frame[frame.decade.eq(decade)]
  b=fit(d,features,genre,year)
  rec=np.array([1,d.loc[d.proven==1,'log_hits'].mean(),d.loc[d.proven==1,'rank_score'].mean()]) if len(features)==3 else None
  out.append(dict(decade=decade,n=len(d),proven_share=d.proven.mean(),premium=float(b@rec) if len(features)==3 else float(b[0]),coefficients=b.tolist()))
 return out
print('BASE',rows_for(f,['proven']))
print('CONTINUOUS',rows_for(f,['proven','log_hits','rank_score']))
# matched wiki: use prior script wiki history as built, restrict to qualified originals and same era
from importlib.machinery import SourceFileLoader
mod=SourceFileLoader('old',str(HERE/'continuous_original_reconciled.py')).load_module()
w,y,genre,overlap=mod.make_wiki()
links=pd.read_csv(D/'imdb_links.csv'); eligible=set(links.loc[links.tmdb_id.isin(f.tmdb_id),'imdb_id'].dropna());w=w[w.imdb_id.isin(eligible)].copy()
# ensure same decade on linked TMDB records
mapyears=f[['tmdb_id','decade']].merge(links,on='tmdb_id').drop_duplicates('imdb_id').set_index('imdb_id')['decade'];w=w[w.decade.eq(w.imdb_id.map(mapyears))]
print('WIKI_COUNTS', w.groupby('decade').size().to_dict())
print('WIKI',rows_for(w,['proven'],genre='primary_genre',year='list_year'))
# Continuous shapley exact check
for name,ds,ge,yr in [('TMDB',f,G,'year'),('WIKI_SHARED',w,'primary_genre','list_year')]:
 decade_fits={}
 for decade in ['1990s','2010s']:
  d=ds[ds.decade.eq(decade)];bb=fit(d,['proven','log_hits','rank_score'],ge,yr)
  mean=np.array([1,d.loc[d.proven.eq(1),'log_hits'].mean(),d.loc[d.proven.eq(1),'rank_score'].mean()]);decade_fits[decade]=(bb,mean)
 b0,x0=decade_fits['1990s'];b1,x1=decade_fits['2010s'];payoff=.5*((b1-b0)@x0+(b1-b0)@x1);comp=.5*(b0@(x1-x0)+b1@(x1-x0));print('SPLIT',name,'payoff',payoff,'composition',comp,'total',payoff+comp)
# team features exactly from reference
teams=pd.read_csv(D/'team_credits.csv').drop_duplicates();teams=teams[teams.role.isin(['director','producer','company'])]
hist=pd.read_csv(D/'history_films.csv');hist['date']=pd.to_datetime(hist.release_date)
fh=f[['tmdb_id','release_date']].copy();fh['focal_date']=pd.to_datetime(fh.release_date)
focused=teams.merge(fh[['tmdb_id','focal_date']],on='tmdb_id',how='inner');past=teams.merge(hist[['tmdb_id','date','revenue_rank_in_year']],on='tmdb_id',how='inner');past=past[past.revenue_rank_in_year.between(1,200)].rename(columns={'tmdb_id':'past_tmdb_id'})
joined=focused.merge(past,on=['role','credit_id'],how='left');valid=joined.date.notna()&(joined.date<joined.focal_date)&(joined.date>=joined.focal_date-pd.DateOffset(years=5))&(joined.past_tmdb_id!=joined.tmdb_id)
hits=joined[valid].groupby(['tmdb_id','role','credit_id']).past_tmdb_id.nunique().rename('hits').reset_index()
member=focused.merge(hits,on=['tmdb_id','role','credit_id'],how='left');member['hits']=member.hits.fillna(0)
agg=member.groupby(['tmdb_id','role']).hits.max().rename('max_hits').reset_index();agg['any_hit']=(agg.max_hits>0).astype(int);agg['log_max_hits']=np.log1p(agg.max_hits)
p=agg.pivot(index='tmdb_id',columns='role',values=['any_hit','log_max_hits']);p.columns=[f'{a}_{b}' for a,b in p.columns];p=p.reset_index();df=f.merge(p,on='tmdb_id',how='left').fillna({x:0 for x in p if x!='tmdb_id'})
features=[f'{a}_{b}' for b in ['director','producer','company'] for a in ['any_hit','log_max_hits']]
teamrows=rows_for(df,['proven']+features);print('TEAM',teamrows)
# save compact outputs
pd.DataFrame([dict(kind='binary',**x) for x in rows_for(f,['proven'])]+[dict(kind='continuous',**x) for x in rows_for(f,['proven','log_hits','rank_score'])]+[dict(kind='team',**x) for x in teamrows]+[dict(kind='wiki',**x) for x in rows_for(w,['proven'],genre='primary_genre',year='list_year')]).to_csv(O/'point_estimates.csv',index=False)
# Precomputed designs, resample lead clusters jointly for TMDB; Wikipedia films by decade.
def prepare_frame(d,features,genre,year):
 d=d.reset_index(drop=True)
 return d,getx(d,features,genre,year),np.log(d.budget_usd.to_numpy(float))
keys=['1990s','2010s']
inputs={}
for k in keys:
 for model,sub,ff,ge,yr in [('binary',f,['proven'],G,'year'),('continuous',f,['proven','log_hits','rank_score'],G,'year'),('team',df,['proven']+features,G,'year'),('wiki',w,['proven'],'primary_genre','list_year')]:
  inputs[k,model]=prepare_frame(sub[sub.decade.eq(k)],ff,ge,yr)
rng=np.random.default_rng(20261124)
clust=pd.Index(sorted(f.actor_id.unique()))
lookup={a:i for i,a in enumerate(clust)}
all_ids={k:np.array([lookup[x] for x in inputs[k,'binary'][0].actor_id]) for k in keys}
B=1000
boot=[]
def estimate(di,model,weights):
 d,X,y=inputs[di,model]
 sw=np.sqrt(weights)
 b=np.linalg.lstsq(X*sw[:,None],y*sw,rcond=None)[0]
 if model=='continuous':
  mask=d.proven.to_numpy()==1
  ww=weights[mask]
  return float(b[1:4]@np.array([1,np.average(d.loc[mask,'log_hits'],weights=ww),np.average(d.loc[mask,'rank_score'],weights=ww)]))
 return float(b[1])
for it in range(B):
 cluster_draws=rng.integers(0,len(clust),len(clust));counts=np.bincount(cluster_draws,minlength=len(clust))
 row={"rep":it}
 for model in ['binary','continuous','team']:
  estimate_by={dec:estimate(dec,model,counts[all_ids[dec]]) for dec in keys}
  row[model+'_delta']=estimate_by['2010s']-estimate_by['1990s']
 row['team_attenuation']=row['team_delta']-row['binary_delta']
 wiki_parts={}
 for dec in keys:
  n=len(inputs[dec,'wiki'][0]);wk=np.bincount(rng.integers(0,n,n),minlength=n)
  wiki_parts[dec]=estimate(dec,'wiki',wk)
 row['wiki_delta']=wiki_parts['2010s']-wiki_parts['1990s']
 boot.append(row)
 if (it+1)%200==0:print('BOOT',it+1,flush=True)
bt=pd.DataFrame(boot);bt.to_csv(O/'bootstrap_1000.csv',index=False)
intervals=[]
for col in bt.columns[1:]:
 v=bt[col];intervals.append({'measure':col,'mean':v.mean(),'lower':v.quantile(.025),'upper':v.quantile(.975),'sd':v.std()})
print('BOOT_SUMMARY',pd.DataFrame(intervals).to_string(index=False))
pd.DataFrame(intervals).to_csv(O/'bootstrap_summary.csv',index=False)
