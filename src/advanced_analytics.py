
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
NOTEBOOK_DIR = BASE_DIR / "notebooks"

REPORT_DIR.mkdir(exist_ok=True)
NOTEBOOK_DIR.mkdir(exist_ok=True)

# Load datasets
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
transactions = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
holdings = pd.read_csv(DATA_DIR / "09_portfolio_holdings.csv")
funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")

nav["date"] = pd.to_datetime(nav["date"])
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

# Calculate daily returns
nav = nav.sort_values(["amfi_code", "date"])
nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
nav = nav.dropna(subset=["daily_return"])

# 1. Historical VaR and CVaR
risk_rows = []

for code, group in nav.groupby("amfi_code"):
    returns = group["daily_return"].dropna()

    var_95 = np.percentile(returns, 5)
    cvar_95 = returns[returns <= var_95].mean()

    risk_rows.append({
        "amfi_code": code,
        "daily_var_95_pct": var_95 * 100,
        "daily_cvar_95_pct": cvar_95 * 100,
        "observations": len(returns)
    })

var_report = pd.DataFrame(risk_rows)
var_report = var_report.merge(
    funds[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
)
var_report.to_csv(REPORT_DIR / "var_cvar_report.csv", index=False)

print("1. VaR and CVaR report created.")

# 2. Rolling 90-day Sharpe for five funds
nav["rolling_sharpe"] = (
    nav.groupby("amfi_code")["daily_return"]
    .transform(
        lambda x: (
            x.rolling(90).mean()
            / x.rolling(90).std()
        ) * np.sqrt(252)
    )
)

top_codes = (
    nav.groupby("amfi_code")["daily_return"]
    .count()
    .sort_values(ascending=False)
    .head(5)
    .index
)

plt.figure(figsize=(12, 6))

for code in top_codes:
    data = nav[nav["amfi_code"] == code]
    name = funds.loc[
        funds["amfi_code"] == code, "scheme_name"
    ].iloc[0]

    plt.plot(
        data["date"],
        data["rolling_sharpe"],
        label=name
    )

plt.title("Rolling 90-Day Sharpe Ratio - Five Mutual Funds")
plt.xlabel("Date")
plt.ylabel("Annualised Rolling Sharpe Ratio")
plt.legend(fontsize=8)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(
    REPORT_DIR / "rolling_sharpe_chart.png",
    dpi=300
)
plt.close()

print("2. Rolling Sharpe chart created.")

# 3. Investor cohort analysis
transactions = transactions.sort_values(
    ["investor_id", "transaction_date"]
)

transactions["cohort_year"] = (
    transactions.groupby("investor_id")["transaction_date"]
    .transform("min").dt.year
)

sip = transactions[
    transactions["transaction_type"].str.upper() == "SIP"
].copy()

cohort_sip = (
    sip.groupby("cohort_year")
    .agg(
        average_sip_amount=("amount_inr", "mean"),
        total_sip_amount=("amount_inr", "sum"),
        sip_transactions=("investor_id", "count")
    )
    .reset_index()
)

invested = transactions.copy()
invested["net_amount"] = np.where(
    invested["transaction_type"].str.upper() == "REDEMPTION",
    -invested["amount_inr"],
    invested["amount_inr"]
)

cohort_invested = (
    invested.groupby("cohort_year")["net_amount"]
    .sum()
    .reset_index(name="total_net_invested")
)

preferences = (
    sip.groupby(["cohort_year", "amfi_code"])
    .agg(
        sip_count=("investor_id", "count"),
        sip_amount=("amount_inr", "sum")
    )
    .reset_index()
)

preferences = preferences.sort_values(
    ["cohort_year", "sip_count", "sip_amount"],
    ascending=[True, False, False]
)

top_preferences = preferences.drop_duplicates(
    "cohort_year"
)[["cohort_year", "amfi_code"]]

top_preferences = top_preferences.merge(
    funds[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
).rename(columns={"scheme_name": "top_fund_preference"})

cohort_report = (
    cohort_sip
    .merge(cohort_invested, on="cohort_year", how="left")
    .merge(top_preferences, on="cohort_year", how="left")
)

cohort_report.to_csv(
    REPORT_DIR / "cohort_analysis.csv",
    index=False
)

print("3. Investor cohort analysis created.")

# 4. SIP continuity analysis
sip_sorted = sip.sort_values(
    ["investor_id", "transaction_date"]
)

sip_sorted["gap_days"] = (
    sip_sorted.groupby("investor_id")["transaction_date"]
    .diff().dt.days
)

sip_continuity = (
    sip_sorted.groupby("investor_id")
    .agg(
        sip_transactions=("transaction_date", "count"),
        average_gap_days=("gap_days", "mean")
    )
    .reset_index()
)

sip_continuity = sip_continuity[
    sip_continuity["sip_transactions"] >= 6
].copy()

sip_continuity["status"] = np.where(
    sip_continuity["average_gap_days"] > 35,
    "at-risk",
    "regular"
)

sip_continuity.to_csv(
    REPORT_DIR / "sip_continuity.csv",
    index=False
)

print("4. SIP continuity analysis created.")

# 5. Fund recommender supporting Sharpe values
sharpe_values = (
    nav.groupby("amfi_code")["daily_return"]
    .agg(["mean", "std"])
    .reset_index()
)

sharpe_values["sharpe_ratio"] = (
    sharpe_values["mean"] / sharpe_values["std"]
) * np.sqrt(252)

sharpe_values = sharpe_values[
    ["amfi_code", "sharpe_ratio"]
]

sharpe_values.to_csv(
    REPORT_DIR / "fund_sharpe_values.csv",
    index=False
)

print("5. Sharpe values prepared for recommender.")

# 6. Sector concentration HHI
sector_data = (
    holdings.groupby(["amfi_code", "sector"])["weight_pct"]
    .sum()
    .reset_index()
)

sector_data["sector_weight"] = sector_data["weight_pct"] / 100

hhi = (
    sector_data.groupby("amfi_code")["sector_weight"]
    .apply(lambda x: (x ** 2).sum())
    .reset_index(name="hhi")
)

equity_funds = funds[
    funds["category"].str.contains(
        "Equity", case=False, na=False
    )
][["amfi_code", "scheme_name"]]

hhi = hhi.merge(
    equity_funds,
    on="amfi_code",
    how="inner"
)

hhi["concentration_level"] = np.select(
    [hhi["hhi"] >= 0.25, hhi["hhi"] >= 0.15],
    ["High", "Moderate"],
    default="Low"
)

hhi.to_csv(
    REPORT_DIR / "sector_hhi.csv",
    index=False
)

plt.figure(figsize=(12, 6))
hhi.sort_values("hhi").plot(
    x="scheme_name",
    y="hhi",
    kind="barh",
    legend=False,
    figsize=(12, 8)
)
plt.title("Sector Concentration HHI - Equity Funds")
plt.xlabel("Herfindahl-Hirschman Index")
plt.ylabel("Equity Fund")
plt.tight_layout()
plt.savefig(
    REPORT_DIR / "sector_hhi_chart.png",
    dpi=300
)
plt.close()

print("6. Sector HHI report and chart created.")

# 7. Generate five evidence-based insights
highest_var = var_report.sort_values(
    "daily_var_95_pct",
    ascending=True
).iloc[0]

largest_cohort = cohort_report.sort_values(
    "total_net_invested",
    ascending=False
).iloc[0]


at_risk_count = (
    sip_continuity["status"] == "at-risk"
).sum()

regular_count = (
    sip_continuity["status"] == "regular"
).sum()

at_risk_rate = (
    at_risk_count / len(sip_continuity) * 100
    if len(sip_continuity) else 0
)

highest_hhi = hhi.sort_values(
    "hhi",
    ascending=False
).iloc[0]

best_sharpe_row = sharpe_values.sort_values(
    "sharpe_ratio",
    ascending=False
).iloc[0]

best_sharpe_code = best_sharpe_row["amfi_code"]

best_sharpe_name = funds.loc[
    funds["amfi_code"] == best_sharpe_code,
    "scheme_name"
].iloc[0]

insights = [
    f"The highest estimated 95% daily VaR in magnitude is for "
    f"{highest_var['scheme_name']} "
    f"({highest_var['daily_var_95_pct']:.2f}%).",

    f"The cohort with the highest total net invested amount is "
    f"{int(largest_cohort['cohort_year'])}, with "
    f"₹{largest_cohort['total_net_invested']:,.0f}.",

    f"Among investors with at least six SIP transactions, "
    f"{at_risk_count} are classified as at-risk "
    f"({at_risk_rate:.1f}%).",

    f"The highest sector concentration HHI is observed for "
    f"{highest_hhi['scheme_name']} "
    f"({highest_hhi['hhi']:.4f}).",

    f"The highest calculated annualised Sharpe ratio belongs to "
    f"{best_sharpe_name}."
]

# Build notebook with findings and deliverable references
try:
    import nbformat as nbf

    notebook = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Advanced Analytics + Risk Metrics\n"
            "Bluestock Mutual Fund Analytics Capstone\n\n"
            "This notebook documents the seven official advanced "
            "analytics requirements. Calculations are generated "
            "from the cleaned project datasets."
        ),
        nbf.v4.new_markdown_cell(
            "## 1. Historical VaR and CVaR\n"
            "95% historical VaR is the 5th percentile of daily "
            "returns. CVaR is the mean of returns at or below "
            "that threshold.\n\n"
            "`reports/var_cvar_report.csv`"
        ),
        nbf.v4.new_markdown_cell(
            "## 2. Rolling 90-Day Sharpe Ratio\n"
            "The annualised rolling Sharpe ratio is calculated "
            "using the specified 90-day rolling mean and standard "
            "deviation, multiplied by the square root of 252.\n\n"
            "`reports/rolling_sharpe_chart.png`"
        ),
        nbf.v4.new_markdown_cell(
            "## 3. Investor Cohort Analysis\n"
            "Investors are grouped by their first transaction year. "
            "The analysis includes average SIP amount, total net "
            "invested and most preferred SIP fund.\n\n"
            "`reports/cohort_analysis.csv`"
        ),
        nbf.v4.new_markdown_cell(
            "## 4. SIP Continuity Analysis\n"
            "Investors with at least six SIP transactions are "
            "analysed using average gaps between transactions. "
            "Average gaps above 35 days are classified as at-risk.\n\n"
            "`reports/sip_continuity.csv`"
        ),
        nbf.v4.new_markdown_cell(
            "## 5. Fund Recommendation Model\n"
            "The separate recommender accepts Low, Moderate or "
            "High risk appetite and returns the top three matching "
            "funds by annualised Sharpe ratio.\n\n"
            "`recommender.py`"
        ),
        nbf.v4.new_markdown_cell(
            "## 6. Sector Concentration Analysis\n"
            "Sector HHI is calculated as the sum of squared "
            "sector-weight proportions for each equity fund.\n\n"
            "`reports/sector_hhi.csv` and "
            "`reports/sector_hhi_chart.png`"
        ),
        nbf.v4.new_markdown_cell(
            "## 7. Five Advanced Insights\n\n" +
            "\n".join(
                f"{i}. {insight}"
                for i, insight in enumerate(insights, 1)
            )
        )
    ]

    notebook.cells = cells
    notebook.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        }
    }

    nbf.write(
        notebook,
        NOTEBOOK_DIR / "Advanced_Analytics.ipynb"
    )

    print("7. Advanced Analytics notebook created.")

except ImportError:
    print("Install nbformat to generate the notebook.")

print("\nADVANCED ANALYTICS COMPLETED.")
print("Check the reports and notebooks folders.")
