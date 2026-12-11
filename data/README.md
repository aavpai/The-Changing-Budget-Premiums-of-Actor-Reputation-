# Data sources and access

The study uses film and actor information from TMDB, IMDb, Wikipedia, Box Office Mojo and Google Books Ngram. The historical actor-hit frame spans 1985–2024; the principal historical comparison focuses on releases during 1990–2019.

- TMDB: https://www.themoviedb.org/
- IMDb: https://www.imdb.com/
- Wikipedia: https://en.wikipedia.org/
- Box Office Mojo: https://www.boxofficemojo.com/
- Google Books Ngram Viewer: https://books.google.com/ngrams/

The source datasets and credentials are intentionally excluded. Public availability of source websites does not imply permission to redistribute their compiled records. Obtain data through authorized channels and review applicable terms.

## Inputs for the historical scripts

Place authorized files locally in this directory. The scripts expect:

- `films.csv`: film identifiers, release dates and years, decade, budget, revenue, franchise identifier and genre indicators.
- `cast.csv`: film identifiers, actor identifiers, billing order and actor names.
- `history_films.csv`: historical film identifiers, release dates, annual revenue rank and installment indicator.
- `history_cast.csv`: historical film and actor identifiers and billing order.

See each script for its exact input columns. These files are not supplied, so the scripts cannot be run against the original sample from this repository alone.

## Additional inputs for the verified core

The mentor-prepared dataset also requires wiki_films.csv, wiki_cast.csv, imdb_links.csv and team_credits.csv for the core cross-source and team analyses. Set MOV19_DATA_ROOT to the parent of the data directory; see ../docs/core_reproduction.md. The December reputation inputs are not included and its code remains incomplete. Do not redistribute source files without authorization.
