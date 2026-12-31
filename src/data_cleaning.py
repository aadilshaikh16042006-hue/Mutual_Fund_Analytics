
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Load and save datasets
def load_data(filename):
    """Load data."""
    return pd.read_csv(RAW_DIR / filename)


def save_data(df, filename):
    """Save data."""
    df.to_csv(PROCESSED_DIR / filename, index=False)
    print(f"Cleaned: {filename} | Rows: {len(df)}")


# 1. Fund Master
def clean_fund_master():
    """Clean fund master."""
    df = load_data("01_fund_master.csv")

    df["launch_date"] = pd.to_datetime(df["launch_date"])
    df = df.drop_duplicates()

    save_data(df, "01_fund_master.csv")


# 2. NAV History
def clean_nav_history():
    """Clean nav history."""
    df = load_data("02_nav_history.csv")

    df["date"] = pd.to_datetime(df["date"])
    df["nav"] = pd.to_numeric(df["nav"])

    df = df.drop_duplicates()
    df = df.sort_values(["amfi_code", "date"])

    if (df["nav"] <= 0).any():
        raise ValueError("Invalid NAV values found.")

    # Fill missing calendar days for each scheme
    all_schemes = []

    for code, group in df.groupby("amfi_code"):
        group = group.set_index("date")

        dates = pd.date_range(
            start=group.index.min(),
            end=group.index.max(),
            freq="D"
        )

        group = group.reindex(dates)
        group["nav"] = group["nav"].ffill()
        group["amfi_code"] = code
        group.index.name = "date"

        all_schemes.append(group.reset_index())

    df = pd.concat(all_schemes, ignore_index=True)
    df = df[["amfi_code", "date", "nav"]]

    save_data(df, "02_nav_history.csv")


# 3. AUM Data
def clean_aum():
    """Clean aum."""
    df = load_data("03_aum_by_fund_house.csv")

    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates()
    df = df.sort_values(["fund_house", "date"])

    save_data(df, "03_aum_by_fund_house.csv")


# 4. Monthly SIP Inflows
def clean_monthly_sip():
    """Clean monthly sip."""
    df = load_data("04_monthly_sip_inflows.csv")

    df["month"] = pd.to_datetime(
        df["month"], format="%Y-%m"
    )

    # Keep missing YoY values as missing, not zero
    df = df.drop_duplicates()
    df = df.sort_values("month")

    save_data(df, "04_monthly_sip_inflows.csv")


# 5. Category Inflows
def clean_category_inflows():
    """Clean category inflows."""
    df = load_data("05_category_inflows.csv")

    df["month"] = pd.to_datetime(
        df["month"], format="%Y-%m"
    )

    df = df.drop_duplicates()
    df = df.sort_values(["month", "category"])

    save_data(df, "05_category_inflows.csv")


# 6. Industry Folio Count
def clean_folio_count():
    """Clean folio count."""
    df = load_data("06_industry_folio_count.csv")

    df["month"] = pd.to_datetime(
        df["month"], format="%Y-%m"
    )

    df = df.drop_duplicates()
    df = df.sort_values("month")

    save_data(df, "06_industry_folio_count.csv")


# 7. Scheme Performance
def clean_scheme_performance():
    """Clean scheme performance."""
    df = load_data("07_scheme_performance.csv")

    columns = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating"
    ]

    for column in columns:
        df[column] = pd.to_numeric(df[column])

    df = df.drop_duplicates()

    if not df["expense_ratio_pct"].between(0.1, 2.5).all():
        raise ValueError("Invalid expense ratio found.")

    save_data(df, "07_scheme_performance.csv")


# 8. Investor Transactions
def clean_transactions():
    """Clean transactions."""
    df = load_data("08_investor_transactions.csv")

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )

    df["amount_inr"] = pd.to_numeric(df["amount_inr"])

    allowed_types = ["SIP", "Lumpsum", "Redemption"]
    allowed_kyc = ["Verified", "Pending"]

    if not df["transaction_type"].isin(allowed_types).all():
        raise ValueError("Invalid transaction type found.")

    if not df["kyc_status"].isin(allowed_kyc).all():
        raise ValueError("Invalid KYC status found.")

    if (df["amount_inr"] <= 0).any():
        raise ValueError("Invalid transaction amount found.")

    df = df.drop_duplicates()
    df = df.sort_values("transaction_date")

    save_data(df, "08_investor_transactions.csv")


# 9. Portfolio Holdings
def clean_portfolio_holdings():
    """Clean portfolio holdings."""
    df = load_data("09_portfolio_holdings.csv")

    df["portfolio_date"] = pd.to_datetime(
        df["portfolio_date"]
    )

    df = df.drop_duplicates()
    df = df.sort_values(["amfi_code", "portfolio_date"])

    save_data(df, "09_portfolio_holdings.csv")


# 10. Benchmark Indices
def clean_benchmarks():
    """Clean benchmarks."""
    df = load_data("10_benchmark_indices.csv")

    df["date"] = pd.to_datetime(df["date"])
    df["close_value"] = pd.to_numeric(df["close_value"])

    df = df.drop_duplicates()
    df = df.sort_values(["index_name", "date"])

    if (df["close_value"] <= 0).any():
        raise ValueError("Invalid benchmark values found.")

    save_data(df, "10_benchmark_indices.csv")


# Run all cleaning tasks
def main():
    """Main."""
    print("\nMUTUAL FUND ANALYTICS - DATA CLEANING\n")

    clean_fund_master()
    clean_nav_history()
    clean_aum()
    clean_monthly_sip()
    clean_category_inflows()
    clean_folio_count()
    clean_scheme_performance()
    clean_transactions()
    clean_portfolio_holdings()
    clean_benchmarks()

    print("\nAll 10 datasets cleaned successfully!")


if __name__ == "__main__":
    main()
