
import json
from pathlib import Path

import pandas as pd


# ==========================================================
# PROJECT PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
NOTEBOOK_DIR = BASE_DIR / "notebooks"

NOTEBOOK_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


# ==========================================================
# LOAD DATA
# ==========================================================

fund_master = pd.read_csv(DATA_DIR / "01_fund_master.csv")
nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv")
sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv")
category = pd.read_csv(DATA_DIR / "05_category_inflows.csv")
folio = pd.read_csv(DATA_DIR / "06_industry_folio_count.csv")
performance = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
transactions = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
holdings = pd.read_csv(DATA_DIR / "09_portfolio_holdings.csv")


# ==========================================================
# CALCULATE FINDINGS
# ==========================================================

unique_investors = transactions.drop_duplicates(
    subset="investor_id"
)

age_counts = unique_investors["age_group"].value_counts()
gender_counts = unique_investors["gender"].value_counts()

top_age = age_counts.idxmax()
top_age_count = int(age_counts.max())

top_gender = gender_counts.idxmax()

top_fund = performance.sort_values(
    "return_1yr_pct", ascending=False
).iloc[0]

small_cap = performance[
    performance["category"] == "Small Cap"
]

small_cap_avg = small_cap["return_1yr_pct"].mean()

nav["date"] = pd.to_datetime(nav["date"])
nav_start = nav["date"].min().strftime("%d %b %Y")
nav_end = nav["date"].max().strftime("%d %b %Y")

aum["date"] = pd.to_datetime(aum["date"])
latest_aum_date = aum["date"].max()
latest_aum = aum[aum["date"] == latest_aum_date]
largest_amc = latest_aum.sort_values(
    "aum_lakh_crore", ascending=False
).iloc[0]

sip["month"] = pd.to_datetime(sip["month"])
sip = sip.sort_values("month")

first_sip = float(sip.iloc[0]["sip_inflow_crore"])
last_sip = float(sip.iloc[-1]["sip_inflow_crore"])

sip_growth = ((last_sip - first_sip) / first_sip) * 100

folio["month"] = pd.to_datetime(folio["month"])
folio = folio.sort_values("month")

first_folio = float(folio.iloc[0]["total_folios_crore"])
last_folio = float(folio.iloc[-1]["total_folios_crore"])

folio_growth = ((last_folio - first_folio) / first_folio) * 100

sip_transactions = transactions[
    transactions["transaction_type"] == "SIP"
]

state_sip = sip_transactions.groupby(
    "state"
)["amount_inr"].sum()

top_state = state_sip.idxmax()

tier_sip = sip_transactions.groupby(
    "city_tier"
)["amount_inr"].sum()

equity_holdings = holdings.merge(
    fund_master[["amfi_code", "category"]],
    on="amfi_code",
    how="left"
)

equity_holdings = equity_holdings[
    equity_holdings["category"] == "Equity"
]

sector_weights = (
    equity_holdings
    .groupby(["amfi_code", "sector"])["weight_pct"]
    .sum()
    .reset_index()
)

sector_average = (
    sector_weights.groupby("sector")["weight_pct"].mean()
)

top_sector = sector_average.idxmax()


# ==========================================================
# TEN KEY FINDINGS
# ==========================================================

findings = [
    (
        f"**Fund composition:** The dataset contains "
        f"{len(fund_master)} schemes, including "
        f"{(fund_master['category'] == 'Equity').sum()} Equity "
        f"and {(fund_master['category'] == 'Debt').sum()} Debt schemes. "
        f"Equity schemes represent the majority of the dataset. "
        f"[Chart: Fund Category Distribution](../reports/fund_category_distribution.png)"
    ),
    (
        f"**Top-performing scheme:** {top_fund['scheme_name']} "
        f"recorded the highest 1-year return at "
        f"{top_fund['return_1yr_pct']:.2f}%. "
        f"[Chart: Top 10 Fund Returns](../reports/top_10_fund_returns.png)"
    ),
    (
        f"**Category performance:** Small Cap schemes recorded "
        f"an average 1-year return of {small_cap_avg:.2f}%. "
        f"[Chart: Average Returns by Category](../reports/average_returns_by_category.png)"
    ),
    (
        f"**NAV coverage:** The NAV dataset contains "
        f"{nav['amfi_code'].nunique()} schemes and {len(nav)} records, "
        f"covering {nav_start} to {nav_end}. "
        f"[Chart: All 40 NAV Trends](../reports/nav_trends_all_40_schemes.html)"
    ),
    (
        f"**AMC assets under management:** "
        f"{largest_amc['fund_house']} had the highest AUM "
        f"on the latest available reporting date, at "
        f"₹{largest_amc['aum_lakh_crore']:.2f} lakh crore. "
        f"[Chart: AUM Growth by Fund House](../reports/aum_growth_by_fund_house.png)"
    ),
    (
        f"**SIP growth:** Monthly SIP inflows increased from "
        f"₹{first_sip:,.0f} crore to ₹{last_sip:,.0f} crore "
        f"over the available period, a change of "
        f"{sip_growth:.2f}%. "
        f"[Chart: Monthly SIP Inflow Trend](../reports/monthly_sip_inflow_trend.html)"
    ),
    (
        f"**Category inflows:** The category inflow dataset "
        f"contains {category['category'].nunique()} categories "
        f"across {category['month'].nunique()} monthly observations. "
        f"The heatmap helps compare changes in category-level flows. "
        f"[Chart: Category Inflow Heatmap](../reports/category_inflow_heatmap.png)"
    ),
    (
        f"**Investor demographics:** The dataset contains "
        f"{len(unique_investors)} unique investors. The largest age "
        f"group is {top_age}, with {top_age_count} investors. "
        f"{top_gender} is the more represented gender group. "
        f"[Charts: Investor Age and Gender](../reports/investor_age_distribution.png)"
    ),
    (
        f"**Geographic distribution:** {top_state} has the highest "
        f"recorded SIP transaction amount among states. "
        f"T30 and B30 SIP transaction distributions are compared "
        f"separately. "
        f"[Charts: State SIP Amount and T30/B30](../reports/sip_amount_by_state.png)"
    ),
    (
        f"**Folio and portfolio analysis:** Folios increased from "
        f"{first_folio:.2f} crore to {last_folio:.2f} crore, "
        f"approximately {folio_growth:.2f}% growth. "
        f"The sector analysis identifies {top_sector} as the highest "
        f"average sector weight in the equity holdings data. "
        f"[Charts: Folio Growth](../reports/folio_count_growth.png) "
        f"and [Sector Allocation](../reports/equity_sector_allocation.png)"
    )
]


# ==========================================================
# CHART GALLERY
# ==========================================================

charts = [
    ("Fund Category Distribution", "fund_category_distribution.png"),
    ("Top 10 Fund Returns", "top_10_fund_returns.png"),
    ("Average Returns by Category", "average_returns_by_category.png"),
    ("Transactions by Type", "transactions_by_type.png"),
    ("Transactions by City Tier", "transactions_by_city_tier.png"),
    ("Top 5 NAV Trends", "top_5_nav_trends.png"),
    ("AUM Growth by Fund House", "aum_growth_by_fund_house.png"),
    ("Category Inflow Heatmap", "category_inflow_heatmap.png"),
    ("Investor Age Distribution", "investor_age_distribution.png"),
    ("SIP Amount by Age Group", "sip_amount_by_age_group.png"),
    ("Investor Gender Distribution", "investor_gender_distribution.png"),
    ("SIP Amount by State", "sip_amount_by_state.png"),
    ("T30 vs B30 SIP Distribution", "sip_t30_b30_distribution.png"),
    ("Folio Count Growth", "folio_count_growth.png"),
    ("NAV Return Correlation Matrix", "nav_return_correlation_matrix.png"),
    ("Equity Sector Allocation", "equity_sector_allocation.png"),
]

missing_charts = [
    filename
    for _, filename in charts
    if not (REPORT_DIR / filename).exists()
]

if missing_charts:
    raise FileNotFoundError(
        "Missing chart files: " + ", ".join(missing_charts)
    )


# ==========================================================
# CREATE NOTEBOOK
# ==========================================================

def markdown_cell(content):
    """Markdown cell."""
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": content.splitlines(keepends=True)
    }


def code_cell(content):
    """Code cell."""
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": content.splitlines(keepends=True)
    }


cells = []

cells.append(markdown_cell(
    "# Mutual Fund Analytics - Exploratory Data Analysis\n\n"
    "**Project:** Bluestock Mutual Fund Analytics Capstone\n\n"
    "**Analysis:** Exploratory Data Analysis (EDA)\n\n"
    "## Objective\n"
    "Analyse mutual fund schemes, NAV trends, AUM, SIP inflows, "
    "investor demographics, geographic distribution, folio growth, "
    "NAV return correlations and portfolio sector allocation.\n\n"
    "## Dataset Overview\n"
    "The analysis uses 10 cleaned datasets containing fund, NAV, "
    "AUM, SIP, investor, folio, performance and portfolio information.\n\n"
    "**Data coverage note:** NAV observations are available from "
    f"{nav_start} to {nav_end}. The available data is used without "
    "inventing missing future observations.\n"
))

cells.append(code_cell(
    "import pandas as pd\n"
    "from pathlib import Path\n"
    "from IPython.display import Image, display\n\n"
    "DATA_DIR = Path('../data/processed')\n"
    "REPORT_DIR = Path('../reports')\n\n"
    "fund_master = pd.read_csv(DATA_DIR / '01_fund_master.csv')\n"
    "nav_history = pd.read_csv(DATA_DIR / '02_nav_history.csv')\n"
    "aum = pd.read_csv(DATA_DIR / '03_aum_by_fund_house.csv')\n"
    "sip = pd.read_csv(DATA_DIR / '04_monthly_sip_inflows.csv')\n"
    "category_inflows = pd.read_csv(DATA_DIR / '05_category_inflows.csv')\n"
    "folio = pd.read_csv(DATA_DIR / '06_industry_folio_count.csv')\n"
    "performance = pd.read_csv(DATA_DIR / '07_scheme_performance.csv')\n"
    "transactions = pd.read_csv(DATA_DIR / '08_investor_transactions.csv')\n"
    "holdings = pd.read_csv(DATA_DIR / '09_portfolio_holdings.csv')\n\n"
    "datasets = {\n"
    "    'Fund Master': fund_master,\n"
    "    'NAV History': nav_history,\n"
    "    'AUM': aum,\n"
    "    'SIP Inflows': sip,\n"
    "    'Category Inflows': category_inflows,\n"
    "    'Folio Count': folio,\n"
    "    'Scheme Performance': performance,\n"
    "    'Transactions': transactions,\n"
    "    'Portfolio Holdings': holdings\n"
    "}\n\n"
    "for name, data in datasets.items():\n"
    "    print(f'{name}: {data.shape}')"
))

cells.append(markdown_cell(
    "## 10 Key EDA Findings\n\n"
    + "\n".join(
        f"{i + 1}. {finding}"
        for i, finding in enumerate(findings)
    )
))

cells.append(markdown_cell(
    "## Visual Analysis - 16 Charts\n\n"
    "The following charts provide visual support for the analysis.\n"
))

for title, filename in charts:
    cells.append(markdown_cell(
        f"### {title}\n\n"
        f"![{title}](../reports/{filename})\n"
    ))

cells.append(markdown_cell(
    "## Interactive Charts\n\n"
    "- [NAV Trends - All 40 Schemes](../reports/nav_trends_all_40_schemes.html)\n"
    "- [Monthly SIP Inflow Trend](../reports/monthly_sip_inflow_trend.html)\n"
))

cells.append(markdown_cell(
    "## Conclusion\n\n"
    "The EDA highlights mutual fund composition, scheme performance, "
    "industry AUM, SIP growth, investor demographics, geographic "
    "investment patterns, folio expansion and equity portfolio exposure. "
    "These findings provide a foundation for further mutual fund "
    "analytics and dashboard development.\n"
))

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

notebook_path = NOTEBOOK_DIR / "EDA_Analysis.ipynb"

with open(notebook_path, "w", encoding="utf-8") as file:
    json.dump(notebook, file, indent=2, ensure_ascii=False)


# ==========================================================
# CREATE SEPARATE FINDINGS REPORT
# ==========================================================

findings_text = (
    "# Mutual Fund Analytics - EDA Findings\n\n"
    "## Ten Key Findings\n\n"
    + "\n".join(
        f"{i + 1}. {finding}"
        for i, finding in enumerate(findings)
    )
    + "\n\n## Data Coverage\n\n"
    f"- NAV schemes: {nav['amfi_code'].nunique()}\n"
    f"- NAV records: {len(nav)}\n"
    f"- NAV date range: {nav_start} to {nav_end}\n"
    f"- Unique investors: {len(unique_investors)}\n"
    f"- Equity schemes analysed: {equity_holdings['amfi_code'].nunique()}\n"
)

findings_path = REPORT_DIR / "EDA_Findings.md"
findings_path.write_text(findings_text, encoding="utf-8")


print("\n========================================")
print("TASK 10 DELIVERABLES CREATED")
print("========================================")
print("Notebook:", notebook_path)
print("Findings:", findings_path)
print("Charts included:", len(charts))
print("Key findings:", len(findings))
