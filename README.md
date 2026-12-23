# Ken French Data Library Pipeline

This pipeline downloads and processes the Fama-French 25 portfolios from Ken French's Data Library.

## Data Source

The data can be downloaded without an account from [Ken French's Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

**Terms of use.** The page is copyright Eugene F. Fama and Kenneth R. French. They provide the data for
academic colleagues and let others use it as academics would, for summary statistics, charts and figures.
They do **not** allow redistribution of the data in any form, including inside distributed software, and they
say the permission may be withdrawn. This repository therefore holds code only: each user downloads the data.

## References

Fama, Eugene F., and Kenneth R. French. "Common risk factors in the returns on stocks and bonds."
Journal of Financial Economics 33.1 (1993): 3-56. (Size x Book-to-Market)

Fama, Eugene F., and Kenneth R. French. "A five-factor asset pricing model."
Journal of Financial Economics 116.1 (2015): 1-22. (Size x Operating Profitability, Size x Investment)

## Outputs

- `ftsfr_french_portfolios_25_daily_size_and_bm.parquet`: Daily 25 portfolios sorted by Size and Book-to-Market
- `ftsfr_french_portfolios_25_daily_size_and_op.parquet`: Daily 25 portfolios sorted by Size and Operating Profitability
- `ftsfr_french_portfolios_25_daily_size_and_inv.parquet`: Daily 25 portfolios sorted by Size and Investment

Each table has the columns `unique_id` (portfolio), `ds` (date) and `y` (daily return, in decimals).

- The returns are Ken French's **value-weighted** returns. They are raw total returns, not in excess of the bill rate.
- Size x Book-to-Market starts in July 1926. The other two start in July 1963.
- Missing days are left out of the tables. They are never filled with zero.

The pull also saves the monthly files in `_data` (`french_portfolios_25_monthly_*.parquet`, dated on the first of
the month). They are not published as datasets.

## Usage

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On the first run it installs Python and every
   package, at the versions in `uv.lock`

2. Run the pipeline:
   ```bash
   uv run doit
   ```

3. View the generated documentation in `docs/index.html`

## Portfolio Construction

The portfolios are formed on the intersection of:
- **Size**: Market equity (5 groups)
- **Characteristic**: Book-to-Market, Operating Profitability, or Investment (5 groups)

This creates 5x5 = 25 portfolios for each characteristic combination.

The breakpoints are quintiles of **NYSE** stocks only, and are then applied to NYSE, AMEX and NASDAQ stocks. The
25 portfolios therefore do not hold equal numbers of stocks. They are formed at the end of each June and held from
July to the next June. Ken French's pages give the details for
[Book-to-Market](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/tw_5_ports.html),
[Operating Profitability](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/tw_5_ports_me_op.html) and
[Investment](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/tw_5_ports_me_inv.html).

## Data Notes

- **Missing codes (fixed in December 2026).** Ken French codes missing data as -99.99 or -999, in percent. The pull
  used to divide these by 100 like any return, so in the files that end in September 2026 `SMALL LoBM` had a return of -99.99% on 1933-08-04.
  This is the only such cell in those files (the file of early 2025 showed 0.00% for that day). One dollar invested in `SMALL LoBM` in July 1926 became 0.0013 dollars by September
  2026 instead of 13.08 (the monthly file gives 13.15), and its annualized mean was 11.8% instead of 12.8%. The
  codes are now masked and the day is left out.
- **A disagreement in the source.** For `ME2 BM5` in March 1937, the daily file compounds to +23.3% and the monthly
  file says +6.4%. Most of the gap comes from one day, 1937-03-16 (+17.56%). We do not know which file is right,
  and we keep the values as published. In general the two files agree closely: the mean absolute gap is about
  0.02 percentage points per month.

## Academic References

### Primary Papers

- **Fama and French (1993)** - "Common risk factors in the returns on stocks and bonds"
  - Journal of Financial Economics 33 (1993): 3-56
  - Defines the 25 portfolios formed on size and book-to-market

- **Fama and French (2015)** - "A five-factor asset pricing model"
  - Journal of Financial Economics 116 (2015): 1-22
  - Adds profitability and investment; the reference for the other two sorts

- **Fama and French (1992)** - "The cross-section of expected stock returns"
  - The Journal of Finance 47.2 (1992): 427-465
  - Earlier evidence on size and book-to-market

### Key Findings

- Size (SMB) and value (HML) factors capture significant cross-sectional variation in stock returns
- The 25 portfolios provide test assets for evaluating asset pricing models
