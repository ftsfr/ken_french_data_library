"""Tests for the Ken French CSV parser, on a small made-up file in the layout of the real ones."""

import io
import os
import zipfile
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pull_fama_french_25_portfolios as pull
import pytest

from pull_fama_french_25_portfolios import load_data_into_dataframe, mask_missing_codes

DAILY_CSV = """This file was made up for a test.
Missing data are indicated by -99.99 or -999.


  Average Value Weighted Returns -- Daily
,SMALL LoBM,ME1 BM2
19330803,    0.00,   -2.59
19330804,  -99.99,   -0.70
19330807,    6.67, -999
19330808,  -99.98,    2.22


  Average Equal Weighted Returns -- Daily
,SMALL LoBM,ME1 BM2
19330803,   50.00,   50.00
19330804,   50.00,   50.00


  Number of Firms in Portfolios
,SMALL LoBM,ME1 BM2
19330803,       3,       9
19330804,       3,       9
"""


def load(tmp_path, text, name):
    csv_path = tmp_path / name
    csv_path.write_text(text)
    return load_data_into_dataframe(csv_path, check_n_rows=False)


def test_only_the_value_weighted_block_is_read(tmp_path):
    df = load(tmp_path, DAILY_CSV, "test_Daily.csv")
    assert list(df.columns) == ["date", "SMALL LoBM", "ME1 BM2"]
    assert list(df["date"]) == list(
        pd.to_datetime(["1933-08-03", "1933-08-04", "1933-08-07", "1933-08-08"])
    )


def test_missing_codes_become_nan_and_other_returns_are_kept(tmp_path):
    df = load(tmp_path, DAILY_CSV, "test_Daily.csv")
    # -99.98 is not a code, so it stays; 0.00 is a real zero return
    np.testing.assert_allclose(df["SMALL LoBM"], [0.0, np.nan, 0.0667, -0.9998])
    np.testing.assert_allclose(df["ME1 BM2"], [-0.0259, -0.0070, np.nan, 0.0222])


def test_monthly_dates_and_codes(tmp_path):
    text = DAILY_CSV.replace("Daily", "Monthly")
    for day, month in [("0803", "08"), ("0804", "09"), ("0807", "10"), ("0808", "11")]:
        text = text.replace(f"1933{day}", f"1933{month}")
    df = load(tmp_path, text, "test.csv")
    assert list(df["date"]) == list(pd.date_range("1933-08-01", periods=4, freq="MS"))
    assert df["SMALL LoBM"].isna().tolist() == [False, True, False, False]


def test_mask_matches_exact_codes_only():
    df = pd.DataFrame({"x": [-99.99, -999.0, -99.98, -100.0, 0.0, 127.94]})
    assert mask_missing_codes(df)["x"].isna().tolist() == [True, True] + [False] * 4


@pytest.mark.parametrize("name", ["A_daily.csv", "A_Daily.csv", "A_DAILY.CSV", "A_daily.CSV"])
def test_capitals_in_the_file_name_do_not_matter(tmp_path, monkeypatch, name):
    """French changes them. Linux then does not find the file, though a Mac does."""
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr(name, DAILY_CSV)
    response = SimpleNamespace(content=content.getvalue(), raise_for_status=lambda: None)
    monkeypatch.setattr(pull.requests, "get", lambda *args, **kwargs: response)
    path = pull.download_and_extract_data("url", "a.zip", "A_daily.csv", tmp_path)
    assert path.name == "A_daily.csv"
    assert sorted(os.listdir(tmp_path)) == ["A_daily.csv", "a.zip"]  # the name on the disk
