# Evidence and reproducibility map

Portfolio snapshot: December 10, 2026. This map was prepared during AI-assisted repository curation; it is not a contemporaneous student lab notebook.

| Research result | Evidence in this repository | Status |
|---|---|---|
| Earlier revenue prediction and actor/franchise identity analysis | code/week2_integrated.py | Historical exploratory implementation |
| Construction of prior theatrical-hit history | code/week5_track_record_and_regressions.py; code/core/MOV19_week5_track_record_and_regressions.py | Historical code and recovered core helper |
| Original-film budget premium by decade | code/core/reconcile.py; results/nov27/point_estimates.csv | Core computational reproduction |
| Change in original-film premium with lead-cluster uncertainty | code/core/reconcile.py; results/nov27/bootstrap_summary.csv | Core computational reproduction |
| Continuous-track-record decomposition | code/core/reconcile.py | Core calculation; prints decomposition |
| Production-team adjustment | code/core/reconcile.py; results/nov27/ | Core computational reproduction |
| Shared Wikipedia film sample | code/core/continuous_original_reconciled.py; code/core/reconcile.py; results/nov27/ | Core cross-source comparison; film resampling |
| Original-versus-franchise comparison | results/reported_estimates.csv | Reported manuscript estimate; final implementation not included |
| Broader Wikipedia sample | results/reported_estimates.csv | Reported manuscript estimate; final implementation not included |
| Within-year permutation, timing and additional sensitivities | Not included | Outside this snapshot |
| December joint theatrical-hit, media-fame, television and award analysis | docs/research_summary.md; results/reported_estimates.csv (combined commercial reputation only) | Reported findings; historical implementation not recovered |
| December four-reputation contrasts and multiplicity correction | Not included | Further methodological reconciliation required |

## Reading the evidence

The point-estimate table and bootstrap summary are separate. A bootstrap mean is not the full-sample estimate. The core original-film change is the difference of the two decade-specific point estimates, and its uncertainty comes from paired resampling.

The original-versus-franchise difference is statistically inconclusive. The December broader Wikipedia sample does not establish an independently declining theatrical-hit coefficient conditional on media fame. Do not interpret imprecise television or award changes as established increases. Do not infer actor compensation or causal effects from budget associations.

New verification and reconstruction performed during December 10 curation should not be represented as original student work. The December reputation specifications are not fully reconciled, and reconstructed scripts are not included in this snapshot.

## Access and limitations

Only selected code and aggregate results are included. An authorized copy of the mentor-prepared source data is required to run the core. The archive does not permit independent reconstruction of the underlying dataset from public sources alone. The student's original manuscript and figures are not included pending separate release review.

This is a partial computational research portfolio, not a complete paper replication archive.
