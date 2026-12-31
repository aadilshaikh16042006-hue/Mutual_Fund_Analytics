
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, event
import sqlite3

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "mutual_fund.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"


# Recreate the database using the updated schema
if DB_PATH.exists():
    DB_PATH.unlink()

connection = sqlite3.connect(DB_PATH)

with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    connection.executescript(file.read())

connection.close()

print("Database tables created!")


# Connect using SQLAlchemy
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")


# Enable foreign key checking
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    """Enable foreign keys."""
    dbapi_connection.execute("PRAGMA foreign_keys = ON")


# Load fund dimension
funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")
funds.to_sql("dim_fund", engine, if_exists="append", index=False)

print("Loaded dim_fund:", len(funds))


# Collect dates from all three datasets
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
transactions = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv")

all_dates = pd.concat([
    pd.to_datetime(nav["date"]),
    pd.to_datetime(transactions["transaction_date"]),
    pd.to_datetime(aum["date"])
])

unique_dates = sorted(all_dates.unique())

date_df = pd.DataFrame({"full_date": unique_dates})
date_df["full_date"] = pd.to_datetime(date_df["full_date"])

date_df["date_id"] = date_df["full_date"].dt.strftime("%Y%m%d").astype(int)
date_df["year"] = date_df["full_date"].dt.year
date_df["month"] = date_df["full_date"].dt.month
date_df["day"] = date_df["full_date"].dt.day
date_df["quarter"] = date_df["full_date"].dt.quarter

date_df["full_date"] = date_df["full_date"].dt.strftime("%Y-%m-%d")

date_df = date_df[
    ["date_id", "full_date", "year", "month", "day", "quarter"]
]

date_df.to_sql("dim_date", engine, if_exists="append", index=False)

print("Loaded dim_date:", len(date_df))


# Create date_id in NAV data
nav["date_id"] = pd.to_datetime(nav["date"]).dt.strftime("%Y%m%d").astype(int)
nav = nav.drop(columns=["date"])

nav.to_sql("fact_nav", engine, if_exists="append", index=False)

print("Loaded fact_nav:", len(nav))


# Create date_id in transaction data
transactions["date_id"] = pd.to_datetime(
    transactions["transaction_date"]
).dt.strftime("%Y%m%d").astype(int)

transactions = transactions.drop(columns=["transaction_date"])

transactions.to_sql(
    "fact_transactions", engine, if_exists="append", index=False
)

print("Loaded fact_transactions:", len(transactions))


# Load performance data
performance = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")

performance.to_sql(
    "fact_performance", engine, if_exists="append", index=False
)

print("Loaded fact_performance:", len(performance))


# Create date_id in AUM data
aum["date_id"] = pd.to_datetime(
    aum["date"]
).dt.strftime("%Y%m%d").astype(int)

aum = aum.drop(columns=["date"])

aum.to_sql("fact_aum", engine, if_exists="append", index=False)

print("Loaded fact_aum:", len(aum))


engine.dispose()

print("\nAll six tables loaded with date relationships!")
