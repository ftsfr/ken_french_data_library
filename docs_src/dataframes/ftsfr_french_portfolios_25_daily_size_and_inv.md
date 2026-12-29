Daily returns of 25 portfolios of US stocks sorted on size and investment, from July 1963. They are Ken French's own series, from his [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). We change only the units and the layout.

## Columns

One row is one portfolio on one trading day.

| Column | Description |
|---|---|
| `unique_id` | Portfolio, with French's names: `SMALL LoINV`, `ME1 INV2`, ... , `BIG HiINV`. `ME1` is the smallest size group and `INV1` the lowest investment. The corners use `SMALL` and `BIG` for `ME1` and `ME5`, and `LoINV` and `HiINV` for `INV1` and `INV5` |
| `ds` | Trading day |
| `y` | Value-weighted return, as a decimal |

## Before you use it

- **Returns are total returns,** with dividends and not in excess of the T-bill rate.
- **The portfolios do not hold equal numbers of stocks,** because the groups are defined by NYSE stocks only.
- **No day is missing.** Days that French codes as missing would be left out, never filled with zero.
- **Do not pass the data on.** The authors allow academic use, such as summary statistics and charts, and no redistribution in any form.

## How it is built

**Stocks.** French uses the stocks of NYSE, AMEX and NASDAQ, with data from CRSP and Compustat. He leaves out companies without a market value in June of $t$, or without total assets for $t-1$ and $t-2$.

**Investment.** The growth of total assets ($AT$) from the fiscal year that ends in calendar year $t-2$ to the one that ends in $t-1$:

$$
INV_{i,t} = \frac{AT_{i,t-1} - AT_{i,t-2}}{AT_{i,t-2}}
$$

**Portfolios.** At the end of each June, stocks are split into five groups on size (market equity, $ME$) and, separately, into five groups on $INV$. The limits between the groups are the quintiles of NYSE stocks. The 25 combinations are held from July of $t$ to June of $t+1$, so the accounting data are at least six months old when they are first used.

**Return.** Each stock counts in proportion to its market equity:

$$
y_{p,d} = \frac{\sum_{i \in p} ME_i\, r_{i,d}}{\sum_{i \in p} ME_i}
$$

where $r_{i,d}$ is the return of stock $i$ on day $d$.

**What we do.** We take the value-weighted table of French's daily file and divide the returns by 100. [His page](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/tw_5_ports_me_inv.html) has the full description of the portfolios.

## How close it is to the paper

Compounded to months, the average excess returns are within 0.01 percentage points a month of Table 1 of the five-factor paper (draft of November 2013), on average over the 25 portfolios. The [replication notes](../replication_notes.md#comparison-with-the-papers) have the comparison.

## Reference

Fama, E., and K. French (2015). "A Five-Factor Asset Pricing Model." *Journal of Financial Economics* 116(1), 1-22.
