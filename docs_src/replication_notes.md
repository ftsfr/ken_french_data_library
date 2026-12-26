# Replication notes: Ken French's 25 portfolios

The method in detail, comparisons with the papers, and limits of the data. For how to get the data, see the [README](../README.md).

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

- **Missing codes.** Ken French codes missing data as -99.99 or -999, in percent. These codes are masked and the day is
  left out. The only such cell in the file that ends in September 2026 is `SMALL LoBM` on 1933-08-04.
- **A disagreement in the source.** For `ME2 BM5` in March 1937, the daily file compounds to +23.3% and the monthly
  file says +6.4%. Most of the gap comes from one day, 1937-03-16 (+17.56%). We do not know which file is right,
  and we keep the values as published. In general the two files agree closely: the mean absolute gap is about
  0.02 percentage points per month.

## Papers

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
