import os
import zipfile
from pathlib import Path

import pandas as pd
import requests

import chartbook

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
MIN_N_ROWS_EXPECTED = 500

# The data library page: "Missing data are indicated by -99.99 or -999."
MISSING_CODES = [-99.99, -999]

DATA_INFO = {
    "Size and Book-to-Market": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_5x5_CSV.zip",
        "zip": "25_Portfolios_5x5_CSV.zip",
        "csv": "25_Portfolios_5x5.csv",
        "parquet": "french_portfolios_25_monthly_size_and_bm.parquet",
    },
    "Size and Book-to-Market Daily": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_5x5_Daily_CSV.zip",
        "zip": "25_Portfolios_5x5_Daily_CSV.zip",
        "csv": "25_Portfolios_5x5_Daily.csv",
        "parquet": "french_portfolios_25_daily_size_and_bm.parquet",
    },
    "Size and Operating Profitability": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_ME_OP_5x5_CSV.zip",
        "zip": "25_Portfolios_ME_OP_5x5_CSV.zip",
        "csv": "25_Portfolios_ME_OP_5x5.csv",
        "parquet": "french_portfolios_25_monthly_size_and_op.parquet",
    },
    "Size and Operating Profitability Daily": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_ME_OP_5x5_daily_CSV.zip",
        "zip": "25_Portfolios_ME_OP_daily_CSV.zip",
        "csv": "25_Portfolios_ME_OP_5x5_daily.csv",
        "parquet": "french_portfolios_25_daily_size_and_op.parquet",
    },
    "Size and Investment": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_ME_INV_5x5_CSV.zip",
        "zip": "25_Portfolios_ME_INV_5x5_CSV.zip",
        "csv": "25_Portfolios_ME_INV_5x5.csv",
        "parquet": "french_portfolios_25_monthly_size_and_inv.parquet",
    },
    "Size and Investment Daily": {
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/25_Portfolios_ME_INV_5x5_daily_CSV.zip",
        "zip": "25_Portfolios_ME_INV_daily_CSV.zip",
        "csv": "25_Portfolios_ME_INV_5x5_daily.csv",
        "parquet": "french_portfolios_25_daily_size_and_inv.parquet",
    },
}


def download_and_extract_data(url, zip, csv, data_dir=DATA_DIR):
    """
    Downloads and extracts the Fama-French 25 Portfolios 5x5 data from the given URL.

    Parameters:
        url (str): URL to the zip file containing the data.
        data_dir (Path): Path to the directory where data will be saved.

    Returns:
        str: Path to the extracted CSV file.
    """
    zip_path = data_dir / zip
    extracted_csv_path = data_dir / csv

    response = requests.get(url)
    response.raise_for_status()
    with open(zip_path, "wb") as f:
        f.write(response.content)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(data_dir)

    # French changes the capitals in the names now and then (daily or Daily, .csv or .CSV).
    # On Linux those are different files, so give the file the name that we expect.
    for path in data_dir.iterdir():
        if path.name.lower() == csv.lower() and path.name != csv:
            path.rename(extracted_csv_path)
            break

    return extracted_csv_path


def mask_missing_codes(df_percent):
    """
    Replaces Ken French's missing-data codes with NaN.

    Expects returns still in percent, as in the CSV files. Only the exact codes
    are masked, so that large but real returns are kept.
    """
    return df_percent.mask(df_percent.isin(MISSING_CODES))


def load_data_into_dataframe(csv_path: Path, check_n_rows: bool = True):
    """
    Loads the value-weighted returns from the extracted CSV file.

    The file holds several blocks, one after the other: value-weighted returns,
    equal-weighted returns, number of firms, and so on. Only the first is read.

    Parameters:
        csv_path (str): Path to the extracted CSV file.

    Returns:
        pd.DataFrame: Value-weighted returns as decimals, missing days as NaN.
    """

    with open(csv_path, "r") as f:
        lines = f.readlines()

    start_index = (
        next(
            i
            for i, line in enumerate(lines)
            if "Average Value Weighted Returns" in line
        )
        + 1
    )

    df = pd.read_csv(csv_path, skiprows=start_index, engine="python")

    df = df.rename({"Unnamed: 0": "date"}, axis=1).reset_index(drop=True)

    separation_index = df[
        df.iloc[:, 0].str.contains("Average Equal Weighted", na=False)
    ].index[0]

    df = df.iloc[:separation_index]

    df.columns = [col.strip() for col in df.columns]
    df["date"] = df["date"].str.strip()

    if "daily" in csv_path.name.lower():
        df["date"] = pd.to_datetime(df["date"], format="%Y%m%d", errors="coerce")
    else:
        df["date"] = pd.to_datetime(df["date"], format="%Y%m", errors="coerce")
    df = df.dropna(subset=["date"])

    if check_n_rows:
        if len(df.date) < MIN_N_ROWS_EXPECTED:
            raise ValueError(
                f"Expected at least {MIN_N_ROWS_EXPECTED} rows, but found {len(df.date)}. "
                + "Validate the csv file or set 'check_n_rows=False'."
            )

    returns_percent = df.set_index("date").astype(float)
    return (mask_missing_codes(returns_percent) / 100).reset_index()


def save_dataframe_to_parquet(df, parquet_name, data_dir=DATA_DIR):
    """
    Saves the DataFrame to a Parquet file.

    Parameters:
        df (pd.DataFrame): The DataFrame to save.
        data_dir (Path): Directory where the Parquet file will be saved.
    """
    output_path = data_dir / parquet_name
    df.to_parquet(output_path)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for port, info in DATA_INFO.items():
        csv_path = download_and_extract_data(
            info["url"], info["zip"], info["csv"], data_dir=DATA_DIR
        )
        df = load_data_into_dataframe(csv_path)
        if df["date"].duplicated().any():
            raise ValueError(f"Duplicate dates found in {port} data.")
        save_dataframe_to_parquet(df, info["parquet"], data_dir=DATA_DIR)
        os.remove(DATA_DIR / info["csv"])
        os.remove(DATA_DIR / info["zip"])
