# The Changing Budget Premiums of Actor Reputation

**Evidence from commercially successful films, 1990–2019**

Research project by Arin-Atharva Pai. This is a curated research companion repository, currently in private review before any public release.

## Repository guide

- [Research summary and reported findings](docs/research_summary.md) — bibliographic details and numerical results from the submitted student research summary.
- [Data and definitions](data/README.md) — source databases, scope and access limitations.
- [Analysis code](code/README.md) — selected historical scripts, their inputs and limitations.
- [Reported aggregate results](results/reported_estimates.csv) — selected estimates transcribed from the submitted summary, not newly generated outputs.
- [Research transparency](docs/research_transparency.md) — attribution, limitations and release status.

## Running selected scripts

Use Python and install the dependencies with `python -m pip install -r requirements.txt`. The selected historical scripts require the corresponding authorized source datasets, which are not included. See the code guide before running them.

The recovered November 27 core implementation has been rerun on the original authorized data, reproducing the primary budget-premium regressions and 1,000-replicate bootstrap. See [core reproduction record](docs/core_reproduction.md), [core code](code/core/reconcile.py) and [aggregate outputs](results/nov27/). The repository is still a partial reproduction package: the full paper, franchise comparison, and December reputation extension have not been reproduced end to end.

## Status

Research in progress; not represented as peer-reviewed or published. The study reports statistical associations, not causal effects on production budgets or actor compensation.

Repository documentation and curation were AI-assisted. The submitted research summary is the source for the reported findings; the repository does not substitute for the student's own research writing.
