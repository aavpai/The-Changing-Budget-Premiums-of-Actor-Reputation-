# The Changing Budget Premiums of Actor Reputation

**Evidence from commercially successful films, 1990–2019**

Research portfolio of Arin-Atharva Pai | December 2026 | Empirical economics

This repository documents selected AI-assisted computational work undertaken in a mentored film-industry research project. It is a curated research portfolio, not a complete replication archive or a peer-reviewed publication.

## Research question

How did the association between established lead actors' reputations and film production budgets change between the 1990s and the 2010s? Does the pattern differ between original and franchise films, and across measures of prior reputation?

## Core evidence

The archived November 27 computational results cover 3,335 qualifying original films: 1,087 in the 1990s, 1,205 in the 2000s and 1,043 in the 2010s.

| Decade | Estimated established-lead log-budget premium |
|---|---:|
| 1990s | 0.878 |
| 2000s | 0.658 |
| 2010s | 0.433 |

The estimated change is **−0.445 log points**, with a 95% lead-actor clustered bootstrap interval of [−0.648, −0.225]. This is an observational association, not an estimate of actor pay or a causal effect of casting. The submitted study's original-versus-franchise contrast is inconclusive. Secondary reputation comparisons have additional reproduction limitations.

## Start here

- [Evidence and reproducibility map](docs/evidence_map.md) — which claims the included code supports, and which remain outside its scope.
- [Research summary](docs/research_summary.md) — selected reported manuscript estimates.
- [Core reproduction record](docs/core_reproduction.md) — sample, estimation, bootstrap, input requirements and instructions.
- [Core analysis](code/core/reconcile.py) — recovered November 27 implementation, adapted for portable paths.
- [Archived aggregate results](results/nov27/) — point estimates and bootstrap summaries.
- [Earlier exploratory analysis](code/README.md) — historical modeling and track-record scripts.
- [Data sources](data/README.md) and [research transparency](docs/research_transparency.md).

## Research contributions and assistance

The mentor supplied prepared input data, research direction, reference findings and methodological guidance. The student's research workflow involved computational reproduction, exploratory modeling, robustness work and interpretation with substantial ChatGPT assistance in implementation, debugging, statistical computation and methodological discussion. Repository curation and documentation are also AI-assisted. The portfolio is not a claim that the student independently discovered the mentor's reference findings or manually wrote every line of code. The student should confirm their individual contribution statement before external release.

## Running the core

Install Python dependencies from requirements.txt and obtain the authorized input files separately. Follow the instructions in [the core reproduction record](docs/core_reproduction.md). Raw data are excluded. The included scripts cannot reproduce every manuscript result.

## Release status

Private review snapshot, v0.1, December 10, 2026. External access requires owner approval. No confidential answer keys, proprietary mentor implementations or raw source datasets are included. This README is AI-assisted portfolio documentation, not the student's application essay or manuscript.
