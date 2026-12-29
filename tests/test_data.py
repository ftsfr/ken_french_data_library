"""
Do the 25 portfolios look like the US stock market, and match the papers that use them?

The returns are Ken French's own, so these tests look for errors in reading his files: the
wrong table, percent instead of decimals, swapped columns, lost or shifted days.
"""

import numpy as np
import pandas as pd
import pytest

SORTS = {"bm": ("LoBM", "HiBM", "BM"), "op": ("LoOP", "HiOP", "OP"), "inv": ("LoINV", "HiINV", "INV")}


def names(sort):
    """French's names, small to big, and low to high within each size."""
    low, high, label = SORTS[sort]
    table = [[f"ME{size} {label}{group}" for group in range(1, 6)] for size in range(1, 6)]
    table[0][0], table[0][4] = f"SMALL {low}", f"SMALL {high}"
    table[4][0], table[4][4] = f"BIG {low}", f"BIG {high}"
    return [name for row in table for name in row]


@pytest.fixture(scope="module")
def pulled(data):
    """The parsed files, daily and monthly, by sort."""

    def read(sort, frequency):
        file = data(f"french_portfolios_25_{frequency}_size_and_{sort}.parquet")
        return pd.read_parquet(file).set_index("date")

    return read


@pytest.fixture(scope="module")
def dataset(data):
    """The FTSFR datasets, one column per portfolio."""

    def read(sort):
        long = pd.read_parquet(data(f"ftsfr_french_portfolios_25_daily_size_and_{sort}.parquet"))
        assert list(long.columns) == ["unique_id", "ds", "y"]
        assert not long.duplicated(["unique_id", "ds"]).any() and long["y"].notna().all()
        return long.pivot(index="ds", columns="unique_id", values="y")[names(sort)]

    return read


def compound(daily):
    return (1 + daily).groupby(daily.index.to_period("M")).prod() - 1


# ---- the files as pulled -------------------------------------------------------------------


@pytest.mark.parametrize("sort,start", [("bm", "1926-07-01"), ("op", "1963-07-01"), ("inv", "1963-07-01")])
def test_layout_and_coverage(pulled, sort, start):
    daily = pulled(sort, "daily")
    assert list(daily.columns) == names(sort)
    assert daily.index[0] == pd.Timestamp(start)
    assert daily.index.is_monotonic_increasing and daily.index.is_unique
    assert (daily.index.dayofweek != 6).all()
    assert daily.stack().between(-0.50, 1.30).all()  # a missing code would be -0.9999 or -9.99


def test_every_trading_day_is_there(pulled):
    """The exchange was open about 300 days a year with Saturdays, which ended in 1952, and
    about 252 since. In 1968 it closed on Wednesdays from June on to catch up on paperwork."""
    index = pulled("bm", "daily").index
    days = pd.Series(1, index=index).groupby(index.year).sum().iloc[1:-1]
    assert days.loc[1927:1951].between(280, 303).all()
    assert days.drop(1968).loc[1953:].between(248, 254).all()
    assert days[1968] == 226
    assert index[index.dayofweek == 5].max() < pd.Timestamp("1952-10-01")
    # The longest gaps are the bank holiday of March 1933 and September 11, 2001
    gaps = index.to_series().diff().dt.days
    assert gaps[gaps > 5].to_dict() == {pd.Timestamp("1933-03-15"): 12, pd.Timestamp("2001-09-17"): 7}


@pytest.mark.parametrize("sort", SORTS)
def test_daily_and_monthly_files_agree(pulled, sort):
    """Daily returns compound to the monthly file. A few months differ in the source itself,
    by up to 17 points in March 1937 (see the replication notes)."""
    monthly = pulled(sort, "monthly")
    monthly.index = monthly.index.to_period("M")
    gap = (compound(pulled(sort, "daily")) - monthly).stack().abs()
    assert gap.index.get_level_values(0).nunique() == len(monthly)
    assert gap.mean() < 0.0003
    assert (gap > 0.01).sum() < 25


@pytest.mark.parametrize("sort", ["op", "inv"])
def test_the_three_files_sort_the_same_stocks(pulled, sort):
    """Each file splits the same five size groups, so the averages over a size group agree."""
    other = pulled(sort, "daily")
    bm = pulled("bm", "daily").loc[other.index[0] :]
    assert bm.index.equals(other.index)
    for size in range(5):
        group = slice(5 * size, 5 * size + 5)
        ours, theirs = bm.iloc[:, group].mean(axis=1), other.iloc[:, group].mean(axis=1)
        assert ours.corr(theirs) > 0.96


# ---- the datasets ----------------------------------------------------------------------------------


@pytest.mark.parametrize("sort", SORTS)
def test_dataset_equals_the_pulled_file(pulled, dataset, sort):
    pd.testing.assert_frame_equal(
        dataset(sort), pulled(sort, "daily"), check_names=False, check_exact=True
    )


def test_known_days(dataset):
    """The average portfolio of large stocks on days that everyone knows."""
    big = dataset("bm").iloc[:, 20:].mean(axis=1)
    assert big.idxmin() == pd.Timestamp("1987-10-19") and big.min() == pytest.approx(-0.19, abs=0.02)
    assert big.idxmax() == pd.Timestamp("1933-03-15")  # the banks open again
    assert big["2020-03-16"] < -0.10 and big["2008-10-13"] > 0.09
    assert big["1929-10-28"] < -0.09 and big["1929-10-29"] < -0.09


def test_small_growth_stocks_grow_as_in_the_monthly_file(pulled, dataset):
    """The code -99.99 on August 4, 1933 once wiped out this portfolio."""
    portfolio = dataset("bm")["SMALL LoBM"]
    assert pd.isna(portfolio["1933-08-04"])
    daily = np.log1p(portfolio).sum()
    monthly = np.log1p(pulled("bm", "monthly")["SMALL LoBM"]).sum()
    assert daily == pytest.approx(monthly, abs=0.10)


# ---- the papers ---------------------------------------------------------------------------------------

# Fama and French (1993), Table 2: mean excess returns, in percent a month, July 1963 to
# December 1991. Rows go from small to big, and columns from low to high book-to-market.
FF1993 = [
    [0.39, 0.70, 0.79, 0.88, 1.01],
    [0.44, 0.71, 0.85, 0.84, 1.02],
    [0.43, 0.66, 0.68, 0.81, 0.97],
    [0.48, 0.35, 0.57, 0.77, 1.05],
    [0.40, 0.36, 0.32, 0.56, 0.59],
]
# Their standard deviations
FF1993_STD = [
    [7.76, 6.84, 6.29, 5.99, 6.27],
    [7.28, 6.42, 5.85, 5.33, 6.06],
    [6.71, 5.71, 5.27, 4.92, 5.69],
    [5.97, 5.44, 5.03, 4.95, 5.75],
    [4.95, 4.70, 4.38, 4.27, 4.85],
]
# Fama and French, "A five-factor asset pricing model", draft of November 2013, Table 1:
# July 1963 to December 2012. The published version (2015) ends a year later.
FF2013 = {
    "bm": [
        [0.19, 0.76, 0.80, 0.97, 1.11],
        [0.42, 0.68, 0.90, 0.90, 0.97],
        [0.45, 0.73, 0.75, 0.85, 1.03],
        [0.56, 0.53, 0.68, 0.81, 0.81],
        [0.42, 0.48, 0.44, 0.52, 0.58],
    ],
    "op": [
        [0.51, 0.89, 0.86, 0.89, 0.82],
        [0.54, 0.74, 0.79, 0.77, 0.93],
        [0.49, 0.73, 0.67, 0.73, 0.89],
        [0.51, 0.61, 0.58, 0.66, 0.78],
        [0.33, 0.28, 0.39, 0.43, 0.54],
    ],
    "inv": [
        [0.96, 0.94, 0.92, 0.86, 0.29],
        [0.88, 0.86, 0.89, 0.85, 0.43],
        [0.86, 0.88, 0.76, 0.79, 0.45],
        [0.74, 0.68, 0.68, 0.71, 0.51],
        [0.67, 0.49, 0.45, 0.44, 0.37],
    ],
}
# Mean one-month T-bill return over the two samples, in percent, from French's factor file
BILL_1991, BILL_2012 = 0.553, 0.424


def test_table_2_of_fama_french_1993(dataset):
    """French has revised the returns since 1993, and a standard error is about 0.3."""
    monthly = compound(dataset("bm")).loc["1963-07":"1991-12"] * 100
    assert len(monthly) == 342
    gap = np.abs(monthly.mean().to_numpy().reshape(5, 5) - BILL_1991 - FF1993)
    assert gap.mean() < 0.06 and gap.max() < 0.20
    ratio = monthly.std().to_numpy().reshape(5, 5) / FF1993_STD
    assert np.abs(ratio - 1).max() < 0.03


@pytest.mark.parametrize("sort", SORTS)
def test_table_1_of_the_five_factor_paper(dataset, sort):
    monthly = compound(dataset(sort)).loc["1963-07":"2012-12"] * 100
    assert len(monthly) == 594
    gap = np.abs(monthly.mean().to_numpy().reshape(5, 5) - BILL_2012 - FF2013[sort])
    assert gap.mean() < 0.03 and gap.max() < 0.08
