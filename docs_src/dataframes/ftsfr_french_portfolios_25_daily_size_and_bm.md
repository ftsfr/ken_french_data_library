Daily returns of 25 portfolios of US stocks sorted on size and book-to-market, from July 1926. They are Ken French's own series, from his [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). We change only the units and the layout.

## Columns

One row is one portfolio on one trading day.

| Column | Description |
|---|---|
| `unique_id` | Portfolio, with French's names: `SMALL LoBM`, `ME1 BM2`, ... , `BIG HiBM`. `ME1` is the smallest size group and `BM1` the lowest book-to-market. The corners use `SMALL` and `BIG` for `ME1` and `ME5`, and `LoBM` and `HiBM` for `BM1` and `BM5` |
| `ds` | Trading day |
| `y` | Value-weighted return, as a decimal |

## Before you use it

- **Returns are total returns,** with dividends and not in excess of the T-bill rate.
- **The portfolios do not hold equal numbers of stocks,** because the groups are defined by NYSE stocks only.
- **One day is missing:** `SMALL LoBM` on August 4, 1933. Days that French codes as missing are left out, never filled with zero.
- **`ME2 BM5` in March 1937 is doubtful.** The daily returns compound to +23.3%, and French's monthly file says +6.4%. We keep the published values.
- **Some portfolios hold few stocks in the early years.** `SMALL LoBM` held one or two firms in 1932 and 1933, with daily returns of up to +128%.
- **Do not pass the data on.** The authors allow academic use, such as summary statistics and charts, and no redistribution in any form.

## How it is built

**Stocks.** French uses the stocks of NYSE, AMEX and NASDAQ, with data from CRSP and Compustat. He leaves out companies without a positive book equity for $t-1$, or without a market value in December of $t-1$ and June of $t$.

**Book-to-market.** Book equity ($BE$) of the last fiscal year that ends in calendar year $t-1$, over market equity at the end of December of $t-1$:

$$
BM_{i,t} = \frac{BE_{i,t-1}}{ME_{i,\text{Dec } t-1}}
$$

Book equity is stockholders' equity plus deferred taxes and investment tax credit, minus preferred stock. French stopped adding deferred taxes for fiscal years from 1993 on.

**Portfolios.** At the end of each June, stocks are split into five groups on size (market equity, $ME$) and, separately, into five groups on $BM$. The limits between the groups are the quintiles of NYSE stocks. The 25 combinations are held from July of $t$ to June of $t+1$, so the accounting data are at least six months old when they are first used.

**Return.** Each stock counts in proportion to its market equity:

$$
y_{p,d} = \frac{\sum_{i \in p} ME_i\, r_{i,d}}{\sum_{i \in p} ME_i}
$$

where $r_{i,d}$ is the return of stock $i$ on day $d$.

**What we do.** We take the value-weighted table of French's daily file and divide the returns by 100. [His page](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/tw_5_ports.html) has the full description of the portfolios.

## How close it is to the paper

Compounded to months, the average excess returns are within 0.04 percentage points a month of Table 2 of Fama and French (1993), on average over the 25 portfolios. The [replication notes](../replication_notes.md#comparison-with-the-papers) have the comparison.

## Reference

Fama, E., and K. French (1993). "Common Risk Factors in the Returns on Stocks and Bonds." *Journal of Financial Economics* 33(1), 3-56.
