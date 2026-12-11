"""MOV19: four nested-CV predictive models by decade. Confidential research code."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import cg, LinearOperator
from sklearn.model_selection import KFold
from sklearn.metrics import r2_score

ROOT = Path(__file__).resolve().parents[1]
ALPHAS = (0.01, 0.1, 1., 10., 100., 1000.)
MODELS = ('base', 'franchise', 'actors', 'both')
D, K = 10, 5

films = pd.read_csv(ROOT / 'data' / 'films.csv')
cast = pd.read_csv(ROOT / 'data' / 'cast.csv')
assert films.tmdb_id.is_unique
assert not cast.duplicated(['tmdb_id', 'actor_id']).any()
GENRES = [c for c in films if c.startswith('g_')]

def fit_predict(Btr, Bte, Ztr, Zte, ytr, alpha):
    q, _ = np.linalg.qr(Btr, mode='reduced')
    if Ztr.shape[1] == 0:
        return Bte @ np.linalg.lstsq(Btr, ytr, rcond=None)[0]
    target = ytr - q @ (q.T @ ytr)
    rhs = np.asarray(Ztr.T @ target).ravel()
    def mv(v):
        z = np.asarray(Ztr @ v).ravel()
        return np.asarray(Ztr.T @ (z - q @ (q.T @ z))).ravel() + alpha*v
    op = LinearOperator((Ztr.shape[1], Ztr.shape[1]), matvec=mv, dtype=float)
    gamma, status = cg(op, rhs, rtol=1e-6, atol=0., maxiter=3000)
    if status != 0:
        raise RuntimeError('Conjugate-gradient ridge solver failed: '+str(status))
    beta = np.linalg.lstsq(Btr, ytr - Ztr @ gamma, rcond=None)[0]
    return np.asarray(Bte @ beta + Zte @ gamma).ravel()

def analyze_decade(df, decade):
    df = df.reset_index(drop=True)
    y = df.log_revenue.to_numpy(float)
    mids = df.tmdb_id.to_numpy()
    years = df.year.to_numpy()
    fids = df.franchise_id.to_numpy()
    core = np.column_stack([df[['log_budget'] + GENRES].to_numpy(float),
                            df.franchise_id.notna().to_numpy(float)])
    credits = cast.loc[(cast.billing_order < D) & cast.tmdb_id.isin(mids),
                       ['tmdb_id','actor_id']]

    def features(tr, te, model):
        year_cols = sorted(set(years[tr]))[1:]
        def base(idx):
            return np.column_stack([np.ones(len(idx)),core[idx],
                    (years[idx,None] == year_cols).astype(float)])
        btr, bte = base(tr),base(te)
        ztr,zte = [],[]
        if model in ('franchise','both'):
            keys=sorted(set(fids[tr][pd.notna(fids[tr])]))
            col={v:j for j,v in enumerate(keys)}
            def identities(idx):
                pairs=[(i,col[x]) for i,x in enumerate(fids[idx]) if x in col]
                rows,cols=zip(*pairs) if pairs else ([],[])
                return sparse.csr_matrix((np.ones(len(rows)),(rows,cols)),
                                         shape=(len(idx),len(keys)))
            ztr.append(identities(tr)); zte.append(identities(te))
        if model in ('actors','both'):
            tr_movies=set(mids[tr])
            freq=credits[credits.tmdb_id.isin(tr_movies)].groupby('actor_id').tmdb_id.nunique()
            eligible=freq.index[freq>=K].tolist()
            col={x:j for j,x in enumerate(eligible)}
            selected=credits[credits.actor_id.isin(col)]
            def actors(idx):
                pos={m:i for i,m in enumerate(mids[idx])}
                subset=selected[selected.tmdb_id.isin(pos)]
                rows=subset.tmdb_id.map(pos).to_numpy(int)
                cols=subset.actor_id.map(col).to_numpy(int)
                counts=np.bincount(rows,minlength=len(idx))
                vals=1./counts[rows] if len(rows) else np.array([])
                return sparse.csr_matrix((vals,(rows,cols)),
                                         shape=(len(idx),len(eligible)))
            ztr.append(actors(tr)); zte.append(actors(te))
        if ztr:
            a=sparse.hstack(ztr,format='csr'); b=sparse.hstack(zte,format='csr')
        else:
            a=sparse.csr_matrix((len(tr),0)); b=sparse.csr_matrix((len(te),0))
        return btr,bte,a,b

    outfolds=[]
    pred={m:np.full(len(df),np.nan) for m in MODELS}
    for kfold,(tr,te) in enumerate(KFold(n_splits=5,shuffle=True,random_state=42).split(y),1):
        record={'decade':decade,'fold':kfold,'n_train':len(tr),'n_test':len(te)}
        tr_fids=set(fids[tr][pd.notna(fids[tr])])
        te_fids=fids[te][pd.notna(fids[te])]
        record['test_franchise_films']=len(te_fids)
        record['covered_franchise_films']=sum(x in tr_fids for x in te_fids)
        inner=list(KFold(n_splits=3,shuffle=True,random_state=42+kfold).split(tr))
        for model in MODELS:
            if model=='base':
                alpha=0.
            else:
                val={a:[] for a in ALPHAS}
                for it,iv in inner:
                    itr,iva=tr[it],tr[iv]
                    Btr,Bva,Ztr,Zva=features(itr,iva,model)
                    for a in ALPHAS:
                        hat=fit_predict(Btr,Bva,Ztr,Zva,y[itr],a)
                        val[a].append(r2_score(y[iva],hat))
                alpha=max(ALPHAS,key=lambda a:np.mean(val[a]))
            Btr,Bte,Ztr,Zte=features(tr,te,model)
            hat=fit_predict(Btr,Bte,Ztr,Zte,y[tr],alpha)
            pred[model][te]=hat
            record[model+'_alpha']=alpha
            record[model+'_r2']=r2_score(y[te],hat)
            record[model+'_n_identities']=Ztr.shape[1]
        record['franchise_first']=record['franchise_r2']-record['base_r2']
        record['actors_first']=record['actors_r2']-record['base_r2']
        record['franchise_after_actors']=record['both_r2']-record['actors_r2']
        record['actors_after_franchise']=record['both_r2']-record['franchise_r2']
        outfolds.append(record)
        print(decade,kfold,{m:round(record[m+'_r2'],4) for m in MODELS},flush=True)
    folds=pd.DataFrame(outfolds)
    pooled={m:r2_score(y,pred[m]) for m in MODELS}
    row={'decade':decade,'n_films':len(df),
         'franchise_coverage':folds.covered_franchise_films.sum()/folds.test_franchise_films.sum()}
    row.update({m+'_pooled_r2':pooled[m] for m in MODELS})
    row.update({m+'_mean_fold_r2':folds[m+'_r2'].mean() for m in MODELS})
    row.update({'franchise_first':pooled['franchise']-pooled['base'],
                'actors_first':pooled['actors']-pooled['base'],
                'franchise_after_actors':pooled['both']-pooled['actors'],
                'actors_after_franchise':pooled['both']-pooled['franchise']})
    return folds,row

def main():
    rows=[]; folds=[]
    for decade in ('1990s','2000s','2010s'):
        frame=films[films.decade==decade]
        detail,summary=analyze_decade(frame,decade)
        rows.append(summary); folds.append(detail)
    out=ROOT/'output';out.mkdir(exist_ok=True)
    pd.concat(folds,ignore_index=True).to_csv(out/'week2_integrated_folds.csv',index=False)
    pd.DataFrame(rows).to_csv(out/'week2_integrated_decades.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))

if __name__=='__main__':
    main()
