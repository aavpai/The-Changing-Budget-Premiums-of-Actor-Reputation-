# Core analysis reproduction record

## Provenance and scope

The core scripts are recovered from the November 27, 2026 methods-exact reconciliation archive generated during the student's AI-assisted research workflow. The analysis rebuilds earlier mentor-side results from mentor-prepared input data; it is computational reproduction, not an independent discovery or independent replication of the same data pipeline. AI was used extensively for programming, debugging, computation and documentation. The student's individual contribution and understanding should be described in their own words and confirmed before release.

On December 10, 2026, an AI-assisted repository curation and verification run changed only environment-dependent paths in the recovered reconciliation implementation and extracted the necessary helper functions from the two archived helper modules. Earlier standalone entry points in those helper modules were omitted. This was a later maintenance and verification activity, not additional student work performed on November 27.

The recovered core and the portable extracted version both ran on the supplied mentor-prepared MOV19-Arin dataset. The two runs generated identical point-estimate and bootstrap-summary CSVs; the bootstrap-summary CSV also matched the November 27 archive. The verified environment used Python 3.13.5, numpy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0. The seed is 20261124. TMDB uses jointly resampled lead clusters (1,000 replicates); the shared Wikipedia comparison uses film resampling by decade.

## Run

Obtain the authorized input data privately. Set MOV19_DATA_ROOT to a directory containing a data subdirectory with films.csv, cast.csv, history_films.csv, history_cast.csv, wiki_films.csv, wiki_cast.csv, imdb_links.csv and team_credits.csv. Do not commit those datasets.

From the repository root:

```bash
python -m pip install -r requirements.txt
export MOV19_DATA_ROOT="/path/to/MOV19-Arin"
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
python code/core/reconcile.py
```

The generated files are placed in results/reproduced (or MOV19_OUTPUT_DIR when set): point_estimates.csv, bootstrap_1000.csv, bootstrap_summary.csv. Compare the point estimates and bootstrap summary with results/nov27. Use numerical tolerance when dependency versions differ. The bootstrap mean is not the full-sample point estimate.

## Verified results

Original-film sample: 1,087 / 1,205 / 1,043 films in the 1990s, 2000s and 2010s. Binary premium 0.877945 to 0.433089, change -0.444856, percentile interval [-0.648333, -0.225139]. Continuous record change -0.426654; decomposition payoff -0.310432 and composition -0.116222. Team-adjusted change -0.249508. Matched Wikipedia change -0.346206. The shared-source estimates are not representative of all films.

## Unresolved scope

The verified core is not a full-paper replication package. It does not generate the original-versus-franchise difference and timing intervals, the permutation test, all sensitivity checks, the broader Wikipedia result, or the December joint reputation results. Original December implementation files were not recovered. The underlying fame, TV and award inputs are available privately but a later preliminary audit did not reconcile all definitions exactly; it is not included as historical student work. Other archive scripts with unresolved dependencies and individual-level audit data remain excluded. Reported results in results/reported_estimates.csv remain distinct from freshly generated core outputs.

No raw source files, credentials, proprietary mentor implementations, or confidential reference answer keys are included. Repository remains for private review pending release clearance.
