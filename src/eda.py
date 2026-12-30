import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from pathlib import Path
import seaborn as sns
from matplotlib.patches import Circle

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# Load datasets
fund_master = pd.read_csv(DATA_DIR / "01_fund_master.csv")
nav_history = pd.read_csv(DATA_DIR / "02_nav_history.csv")
aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv")
sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv")
category_inflows = pd.read_csv(DATA_DIR / "05_category_inflows.csv")
folio = pd.read_csv(DATA_DIR / "06_industry_folio_count.csv")
performance = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
transactions = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
holdings = pd.read_csv(DATA_DIR / "09_portfolio_holdings.csv")
benchmarks = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv")

print("MUTUAL FUND ANALYTICS - EDA")
print("=" * 50)

# Dataset overview
print("\nDataset Overview")

datasets = {
    "Fund Master": fund_master,
    "NAV History": nav_history,
    "AUM": aum,
    "SIP Inflows": sip,
    "Category Inflows": category_inflows,
    "Folio Count": folio,
    "Scheme Performance": performance,
    "Transactions": transactions,
    "Portfolio Holdings": holdings,
    "Benchmark Indices": benchmarks
}

for name, df in datasets.items():
    print(f"{name}: {df.shape}")

# Fund category analysis
print("\nFund Category Distribution")

category_count = fund_master["category"].value_counts()
print(category_count)

# Create category distribution chart
plt.figure(figsize=(8, 5))
category_count.plot(kind="bar")

plt.title("Mutual Fund Schemes by Category")
plt.xlabel("Category")
plt.ylabel("Number of Schemes")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(REPORT_DIR / "fund_category_distribution.png")
plt.show()

print("\nCategory chart saved successfully!")


# Scheme Performance Analysis
print("\nTop 10 Schemes by 1-Year Return")

top_schemes = performance.sort_values(
    by="return_1yr_pct",
    ascending=False
).head(10)

print(
    top_schemes[
        ["scheme_name", "category", "return_1yr_pct"]
    ].to_string(index=False)
)

# Plot top 10 schemes
plt.figure(figsize=(10, 6))

plt.barh(
    top_schemes["scheme_name"],
    top_schemes["return_1yr_pct"]
)

plt.title("Top 10 Mutual Funds by 1-Year Return")
plt.xlabel("1-Year Return (%)")
plt.ylabel("Scheme")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(REPORT_DIR / "top_10_fund_returns.png")
plt.show()

print("\nPerformance chart saved successfully!")


# Average Returns by Category
print("\nAverage Returns by Category")

avg_returns = performance.groupby("category")[
    ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]
].mean().round(2)

print(avg_returns)

# Create comparison chart
avg_returns.plot(kind="bar", figsize=(10, 6))

plt.title("Average Mutual Fund Returns by Category")
plt.xlabel("Fund Category")
plt.ylabel("Average Return (%)")
plt.xticks(rotation=45)
plt.legend(["1-Year", "3-Year", "5-Year"])
plt.tight_layout()

plt.savefig(REPORT_DIR / "average_returns_by_category.png")
plt.show()

print("\nAverage returns chart saved successfully!")



# Investor Transaction Analysis

print("\nTransaction Analysis")

# Transactions by type
transaction_summary = transactions.groupby("transaction_type")[
    "amount_inr"
].agg(["count", "sum"]).round(2)

print("\nTransactions by Type:")
print(transaction_summary)

# Plot transaction counts
plt.figure(figsize=(8, 5))

transactions["transaction_type"].value_counts().plot(kind="bar")

plt.title("Investor Transactions by Type")
plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(REPORT_DIR / "transactions_by_type.png")
plt.show()

# Transactions by city tier
print("\nTransactions by City Tier")

city_summary = transactions.groupby("city_tier")[
    "amount_inr"
].agg(["count", "sum"]).round(2)

print(city_summary)

city_summary["count"].plot(
    kind="bar",
    figsize=(8, 5)
)

plt.title("Investor Transactions by City Tier")
plt.xlabel("City Tier")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(REPORT_DIR / "transactions_by_city_tier.png")
plt.show()

print("\nTransaction analysis charts saved successfully!")


# NAV Trend Analysis

print("\nNAV Trend Analysis")

# Find top 5 schemes
top_5_codes = performance.sort_values(
    by="return_1yr_pct",
    ascending=False
).head(5)["amfi_code"]

# Filter NAV data
top_nav = nav_history[
    nav_history["amfi_code"].isin(top_5_codes)
].copy()

top_nav["date"] = pd.to_datetime(top_nav["date"])

# Add scheme names
top_nav = top_nav.merge(
    fund_master[["amfi_code", "scheme_name"]],
    on="amfi_code"
)

# Plot NAV trends
plt.figure(figsize=(12, 6))

for scheme, data in top_nav.groupby("scheme_name"):
    plt.plot(data["date"], data["nav"], label=scheme)

plt.title("NAV Trends of Top 5 Mutual Fund Schemes")
plt.xlabel("Date")
plt.ylabel("NAV")
plt.legend(fontsize=8)
plt.tight_layout()

plt.savefig(REPORT_DIR / "top_5_nav_trends.png")
plt.show()

print("\nNAV trend chart saved successfully!")


# Official EDA Task 1: NAV Trends for All 40 Schemes

print("\nNAV Trends - All 40 Schemes")

nav_data = nav_history.copy()
nav_data["date"] = pd.to_datetime(nav_data["date"])

nav_data = nav_data.merge(
    fund_master[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
)

fig = px.line(
    nav_data,
    x="date",
    y="nav",
    color="scheme_name",
    title="Daily NAV Trends - All 40 Mutual Fund Schemes",
    labels={
        "date": "Date",
        "nav": "NAV (₹)",
        "scheme_name": "Mutual Fund Scheme"
    }
)

# Highlight the periods specified in the project brief
fig.add_vrect(
    x0="2023-01-01",
    x1="2023-12-31",
    fillcolor="green",
    opacity=0.08,
    line_width=0,
    annotation_text="2023 Rally"
)

fig.add_vrect(
    x0="2024-01-01",
    x1="2024-12-31",
    fillcolor="red",
    opacity=0.06,
    line_width=0,
    annotation_text="2024 Correction"
)

fig.update_layout(
    height=750,
    hovermode="x unified",
    legend_title="Mutual Fund Schemes"
)

fig.write_html(
    REPORT_DIR / "nav_trends_all_40_schemes.html"
)

print("Schemes plotted:", nav_data["amfi_code"].nunique())
print("NAV records:", len(nav_data))
print("Interactive NAV chart saved successfully!")

# Official EDA Task 2: AUM Growth by Fund House

print("\nAUM Growth by Fund House")

aum_data = aum.copy()
aum_data["date"] = pd.to_datetime(aum_data["date"])
aum_data["year"] = aum_data["date"].dt.year

# Keep the latest available AUM snapshot for each year
aum_yearly = (
    aum_data.sort_values("date")
    .groupby(["fund_house", "year"])
    .tail(1)
)

# Sort fund houses by their latest AUM
latest_aum = aum_yearly[aum_yearly["year"] == 2025]
fund_order = latest_aum.sort_values(
    "aum_lakh_crore", ascending=False
)["fund_house"].tolist()

plt.figure(figsize=(16, 8))

sns.barplot(
    data=aum_yearly,
    x="fund_house",
    y="aum_lakh_crore",
    hue="year",
    order=fund_order,
    errorbar=None
)

plt.title("AUM Growth by Fund House (2022–2025)")
plt.xlabel("Fund House")
plt.ylabel("AUM (₹ Lakh Crore)")
plt.xticks(rotation=45, ha="right")
plt.legend(title="Year")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "aum_growth_by_fund_house.png",
    dpi=300
)

plt.show()

print("AUM chart saved successfully!")
print("\nLatest 2025 AUM:")
print(
    latest_aum[
        ["fund_house", "aum_lakh_crore"]
    ].sort_values("aum_lakh_crore", ascending=False).to_string(index=False)
)

# Official EDA Task 3: Monthly SIP Inflow Trend

print("\nMonthly SIP Inflow Trend")

sip_data = sip.copy()
sip_data["month"] = pd.to_datetime(sip_data["month"])
sip_data = sip_data.sort_values("month")

fig = px.line(
    sip_data,
    x="month",
    y="sip_inflow_crore",
    markers=True,
    title="Monthly SIP Inflows in India (January 2022 – December 2025)",
    labels={
        "month": "Month",
        "sip_inflow_crore": "SIP Inflow (₹ Crore)"
    }
)

# Highlight December 2025 milestone
fig.add_annotation(
    x=sip_data["month"].iloc[-1],
    y=sip_data["sip_inflow_crore"].iloc[-1],
    text="₹31,002 Crore - December 2025",
    showarrow=True,
    arrowhead=2
)

fig.update_layout(
    height=650,
    hovermode="x unified"
)

fig.write_html(
    REPORT_DIR / "monthly_sip_inflow_trend.html"
)

print("SIP records:", len(sip_data))
print(
    "December 2025 SIP inflow:",
    sip_data.iloc[-1]["sip_inflow_crore"],
    "Crore"
)
print("Interactive SIP chart saved successfully!")

# Official EDA Task 4: Category-wise Inflow Heatmap

print("\nCategory-wise Inflow Heatmap")

category_data = category_inflows.copy()
category_data["month"] = pd.to_datetime(category_data["month"])

# Create category vs month pivot table
category_pivot = category_data.pivot(
    index="category",
    columns="month",
    values="net_inflow_crore"
)

# Format month labels
category_pivot.columns = [
    pd.to_datetime(col).strftime("%b %Y")
    for col in category_pivot.columns
]

plt.figure(figsize=(16, 9))

sns.heatmap(
    category_pivot,
    annot=True,
    fmt=".0f",
    cmap="YlGnBu",
    linewidths=0.5,
    cbar_kws={"label": "Net Inflow (₹ Crore)"}
)

plt.title("Category-wise Mutual Fund Net Inflows (2024–2025)")
plt.xlabel("Month")
plt.ylabel("Fund Category")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "category_inflow_heatmap.png",
    dpi=300
)

plt.show()

print("Categories:", category_pivot.shape[0])
print("Months:", category_pivot.shape[1])
print("Category inflow heatmap saved successfully!")


# Official EDA Task 5: Investor Demographics

print("\nInvestor Demographics")

# Use unique investors for demographic distribution
investor_data = transactions.drop_duplicates(
    subset="investor_id"
).copy()

age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]

# 1. Investor Age Group Distribution
age_counts = (
    investor_data["age_group"]
    .value_counts()
    .reindex(age_order)
    .dropna()
)

plt.figure(figsize=(9, 7))

plt.pie(
    age_counts,
    labels=age_counts.index.tolist(),
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Investor Age Group Distribution")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "investor_age_distribution.png",
    dpi=300
)

plt.show()


# 2. SIP Amount Distribution by Age Group
sip_demographics = transactions[
    transactions["transaction_type"] == "SIP"
].copy()

plt.figure(figsize=(11, 7))

sns.boxplot(
    data=sip_demographics,
    x="age_group",
    y="amount_inr",
    order=age_order
)

plt.title("SIP Amount Distribution by Investor Age Group")
plt.xlabel("Age Group")
plt.ylabel("SIP Amount (₹)")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "sip_amount_by_age_group.png",
    dpi=300
)

plt.show()


# 3. Investor Gender Distribution
gender_counts = investor_data["gender"].value_counts()

plt.figure(figsize=(8, 7))

plt.pie(
    gender_counts,
    labels=gender_counts.index.tolist(),
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Investor Gender Distribution")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "investor_gender_distribution.png",
    dpi=300
)

plt.show()

print("Unique investors:", len(investor_data))
print("\nAge group distribution:")
print(age_counts)

print("\nGender distribution:")
print(gender_counts)

print("\nAll three investor demographic charts saved successfully!")


# ==========================================================
# TASK 6: GEOGRAPHIC DISTRIBUTION
# ==========================================================

print("\nTASK 6: Geographic Distribution")

sip_geo = transactions[
    transactions["transaction_type"] == "SIP"
].copy()

# State-wise SIP investment
state_sip = (
    sip_geo.groupby("state")["amount_inr"]
    .sum()
    .sort_values(ascending=True)
)

plt.figure(figsize=(12, 8))
plt.barh(
    state_sip.index.astype(str).tolist(),
    state_sip.to_numpy(dtype=float)
)
plt.title("State-wise SIP Investment Distribution")
plt.xlabel("Total SIP Amount (INR)")
plt.ylabel("State")
plt.tight_layout()
plt.savefig(REPORT_DIR / "sip_amount_by_state.png", dpi=300)
plt.show()

# T30 vs B30 distribution
tier_sip = sip_geo.groupby("city_tier")["amount_inr"].sum()

plt.figure(figsize=(8, 7))
plt.pie(
    tier_sip.to_numpy(dtype=float),
    labels=tier_sip.index.astype(str).tolist(),
    autopct="%1.1f%%",
    startangle=90
)
plt.title("SIP Investment Distribution: T30 vs B30")
plt.tight_layout()
plt.savefig(REPORT_DIR / "sip_t30_b30_distribution.png", dpi=300)
plt.show()

print("Geographic distribution charts saved!")



# ==========================================================
# TASK 7: FOLIO COUNT GROWTH
# ==========================================================

print("\nTASK 7: Folio Count Growth")

folio_data = folio.copy()
folio_data["month"] = pd.to_datetime(folio_data["month"])
folio_data = folio_data.sort_values("month")

plt.figure(figsize=(13, 7))

plt.plot(
    folio_data["month"],
    folio_data["total_folios_crore"],
    marker="o",
    linewidth=2
)

first = folio_data.iloc[0]
last = folio_data.iloc[-1]

plt.annotate(
    f'{first["total_folios_crore"]:.2f} Cr',
    (first["month"], first["total_folios_crore"]),
    xytext=(10, 15),
    textcoords="offset points"
)

plt.annotate(
    f'{last["total_folios_crore"]:.2f} Cr',
    (last["month"], last["total_folios_crore"]),
    xytext=(-65, 15),
    textcoords="offset points"
)

plt.title("Growth of Mutual Fund Folios (2022–2025)")
plt.xlabel("Month")
plt.ylabel("Total Folios (Crore)")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(REPORT_DIR / "folio_count_growth.png", dpi=300)
plt.show()

print("Starting folios:", first["total_folios_crore"], "Crore")
print("Latest folios:", last["total_folios_crore"], "Crore")
print("Folio growth chart saved!")


# ==========================================================
# TASK 8: NAV RETURN CORRELATION MATRIX
# ==========================================================

print("\nTASK 8: NAV Return Correlation Matrix")

nav_corr_data = nav_history.copy()
nav_corr_data["date"] = pd.to_datetime(nav_corr_data["date"])

# Select 10 funds
selected_funds = (
    fund_master.sort_values("amfi_code")
    .head(10)[["amfi_code", "scheme_name"]]
)

selected_codes = selected_funds["amfi_code"].tolist()

nav_corr_data = nav_corr_data[
    nav_corr_data["amfi_code"].isin(selected_codes)
].copy()

nav_corr_data = nav_corr_data.sort_values(
    ["amfi_code", "date"]
)

# Calculate daily NAV returns
nav_corr_data["daily_return_pct"] = (
    nav_corr_data.groupby("amfi_code")["nav"]
    .pct_change() * 100
)

# Convert data into a correlation matrix
returns_pivot = nav_corr_data.pivot(
    index="date",
    columns="amfi_code",
    values="daily_return_pct"
)

correlation = returns_pivot.corr()

# Replace AMFI codes with scheme names
scheme_names = dict(
    zip(selected_funds["amfi_code"], selected_funds["scheme_name"])
)

correlation = correlation.rename(
    index=scheme_names,
    columns=scheme_names
)

plt.figure(figsize=(13, 10))

sns.heatmap(
    correlation,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
    linewidths=0.5
)

plt.title("Daily NAV Return Correlation - 10 Selected Mutual Funds")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "nav_return_correlation_matrix.png",
    dpi=300
)

plt.show()

print("Funds analysed:", len(correlation))
print("NAV correlation chart saved!")


# ==========================================================
# TASK 9: TOP HOLDINGS SECTOR DISTRIBUTION
# ==========================================================

print("\nTASK 9: Equity Fund Sector Allocation")

# Merge holdings with fund categories
equity_holdings = holdings.merge(
    fund_master[["amfi_code", "category"]],
    on="amfi_code",
    how="left"
)

# Select equity funds
equity_holdings = equity_holdings[
    equity_holdings["category"] == "Equity"
].copy()

# Calculate sector weights per fund
fund_sector_weights = (
    equity_holdings
    .groupby(["amfi_code", "sector"])["weight_pct"]
    .sum()
    .reset_index()
)

# Calculate average sector allocation
sector_allocation = (
    fund_sector_weights
    .groupby("sector")["weight_pct"]
    .mean()
    .sort_values(ascending=False)
)

# Create donut chart
plt.figure(figsize=(10, 9))

plt.plot(
    folio_data["month"].dt.to_pydatetime().tolist(),
    folio_data["total_folios_crore"].astype(float).tolist(),
    marker="o",
    linewidth=2
)

centre_circle = Circle((0, 0), 0.55, fc="white")
plt.gca().add_artist(centre_circle)

plt.title("Average Sector Allocation Across Equity Mutual Funds")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "equity_sector_allocation.png",
    dpi=300
)

plt.show()

print("Equity schemes analysed:", equity_holdings["amfi_code"].nunique())
print("\nSector allocation:")
print(sector_allocation.round(2))

print("Sector allocation chart saved!")


# ==========================================================
# TASKS 6-9 COMPLETED
# ==========================================================

print("\n==========================================")
print("EDA TASKS 6-9 COMPLETED")
print("==========================================")
