# Ken French Data Library

Daily returns of the Fama-French 25 portfolios, in three versions, from Ken French's Data Library.

**Replication.** These are Ken French's own series, with their values unchanged except for the units (see the [replication notes](docs_src/replication_notes.md#data-notes)).

## What you get

| File in `_data/` | 25 portfolios sorted on size and | From |
|---|---|---|
| `ftsfr_french_portfolios_25_daily_size_and_bm.parquet` | book-to-market | July 1926 |
| `ftsfr_french_portfolios_25_daily_size_and_op.parquet` | operating profitability | July 1963 |
| `ftsfr_french_portfolios_25_daily_size_and_inv.parquet` | investment | July 1963 |

Columns: `unique_id` (the portfolio), `ds` (date) and `y` (return, as a decimal).

## Quickstart

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). No account is required.

```bash
uv tool install chartbook-cli  # once, for every project
git clone https://github.com/ftsfr/ken_french_data_library.git
cd ken_french_data_library
uv run doit
```

The files are written to `_data/`, and a site with charts and documentation to `docs/index.html`.

### Check that your data match ours

To match the data used on the current version of the FTSFR website, run:

```bash
uv run chartbook lock --check
```

It compares your files with the hashes in `chartbook.lock`. They match if every line has a ✓: `exact match`, or
`rows match through <date>` if your pull has newer rows. A ✗ names the dates that differ, for example because the source
has revised its data.

## Before you use the data

- **Returns are value-weighted total returns,** not in excess of the bill rate.
- **Missing days are left out.** They are never filled with zero.
- **Portfolios hold different numbers of stocks,** because the breakpoints come from NYSE stocks only.
- **`ME2 BM5` in March 1937** differs between Ken French's daily and monthly files. We keep the values as published.

## Method

The pipeline puts Ken French's files in the FTSFR format. The portfolios are formed at the end of each June, from five groups on size and five on the other characteristic, and held for a year.

## Data sources

The data can be downloaded without an account from [Ken French's Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

**Terms of use.** The page is copyright Eugene F. Fama and Kenneth R. French. They provide the data for
academic colleagues and let others use it as academics would, for summary statistics, charts and figures.
They do **not** allow redistribution of the data in any form, including inside distributed software, and they
say the permission may be withdrawn. This repository therefore holds code only: each user downloads the data.

## References

- Fama, E., and K. French (1993). "Common Risk Factors in the Returns on Stocks and Bonds." *Journal of Financial Economics* 33(1), 3-56. (Book-to-market)
- Fama, E., and K. French (2015). "A Five-Factor Asset Pricing Model." *Journal of Financial Economics* 116(1), 1-22. (Operating profitability and investment)

## More

- [Documentation of each file](docs_src/dataframes/): what it holds and how it is computed
- [Replication notes](docs_src/replication_notes.md): the method in detail, comparisons with the papers, and limits of the data
- [Changelog](CHANGELOG.md): changes to the data
