# Bluestock Mutual Fund Analytics

## Project Overview

Bluestock Mutual Fund Analytics is a data analytics capstone project focused on analysing mutual fund performance, Net Asset Value (NAV), investor transactions, Assets Under Management (AUM), Systematic Investment Plan (SIP) trends, and investment risk.

The project uses Python, Pandas, SQLite, SQL, Jupyter Notebook, and Power BI to transform raw datasets into meaningful analytical insights and interactive dashboards.

## Project Objectives

- Ingest and clean mutual fund datasets.
- Perform exploratory data analysis (EDA).
- Design and populate a relational SQLite database.
- Analyse fund performance and investment risk.
- Calculate Value at Risk (VaR), Conditional Value at Risk (CVaR), and Sharpe ratios.
- Analyse investor cohorts and SIP continuity.
- Build a risk-based mutual fund recommender.
- Develop an interactive Power BI dashboard.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytics |
| Pandas, NumPy | Data cleaning and calculations |
| Matplotlib, Seaborn, Plotly | Data visualisation |
| SQLite, SQLAlchemy | Database design and management |
| Jupyter Notebook | EDA and advanced analytics |
| Power BI | Interactive dashboard |
| Git and GitHub | Version control |

## Dataset Description

The project contains 10 datasets:

| File | Description |
|---|---|
| `01_fund_master.csv` | Mutual fund scheme information |
| `02_nav_history.csv` | Historical NAV records |
| `03_aum_by_fund_house.csv` | Assets under management |
| `04_monthly_sip_inflows.csv` | Monthly SIP investment trends |
| `05_category_inflows.csv` | Category-wise investment inflows |
| `06_industry_folio_count.csv` | Mutual fund folio statistics |
| `07_scheme_performance.csv` | Scheme performance and risk indicators |
| `08_investor_transactions.csv` | Investor transaction records |
| `09_portfolio_holdings.csv` | Portfolio and sector holdings |
| `10_benchmark_indices.csv` | Benchmark index history |

The cleaned datasets are stored in `data/processed/`.

## Project Architecture

```text
Mutual_Fund_Analytics/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── mutual_fund.db
│
├── notebooks/
│   ├── EDA_Analysis.ipynb
│   └── Advanced_Analytics.ipynb
│
├── reports/
│   ├── EDA_Findings.md
│   ├── Dashboard.pdf
│   ├── var_cvar_report.csv
│   ├── rolling_sharpe_chart.png
│   ├── cohort_analysis.csv
│   ├── sip_continuity.csv
│   └── sector_hhi.csv
│
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
│
├── src/
│   ├── data_cleaning.py
│   ├── database.py
│   ├── eda.py
│   ├── advanced_analytics.py
│   ├── create_eda_notebook.py
│   └── test_queries.py
│
├── data_ingestion.py
├── live_nav_fetch.py
├── verify_scheme_codes.py
├── recommender.py
├── run_pipeline.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/aadilshaikh16042006-hue/Mutual_Fund_Analytics.git
cd Mutual_Fund_Analytics
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Project

Run the complete analytics pipeline from the project root:

```bash
python run_pipeline.py
```

The master pipeline executes these stages:

1. Data cleaning and preprocessing.
2. SQLite database creation and data loading.
3. SQL analytical query verification.
4. Exploratory data analysis.
5. Advanced analytics and risk metrics.

The pipeline stops if a required stage fails.

## Database Design

The project uses SQLite and SQLAlchemy.

The database file is:

`data/mutual_fund.db`

It contains six analytical tables:

- `dim_fund`
- `dim_date`
- `fact_nav`
- `fact_transactions`
- `fact_performance`
- `fact_aum`

Ten analytical SQL queries are available in `sql/analysis_queries.sql`.

## Exploratory Data Analysis

EDA examines:

- Mutual fund category distribution.
- Top-performing schemes.
- Average returns by category.
- NAV trends and correlations.
- AUM growth by fund house.
- SIP and category inflow trends.
- Investor age and gender distribution.
- Transactions by type and city tier.
- Folio growth and sector allocation.

The EDA notebook and visual outputs are available in `notebooks/` and `reports/`.

## Advanced Analytics and Risk Metrics

The advanced analytics module includes:

- Historical 95% Value at Risk (VaR).
- Conditional Value at Risk (CVaR).
- Rolling 90-day Sharpe ratio.
- Investor cohort analysis.
- SIP continuity analysis.
- Risk-based mutual fund recommendations.
- Sector concentration analysis using the Herfindahl-Hirschman Index (HHI).

The results are saved in the `reports/` directory.

## Mutual Fund Recommender

The `recommender.py` module recommends mutual fund schemes based on the selected risk appetite.

It ranks eligible schemes using their Sharpe ratios and returns the top three recommendations.

Run:

```bash
python recommender.py
```

## Power BI Dashboard

Open `Mutual_Fund_Analytics.pbix` using Microsoft Power BI Desktop.

The dashboard contains five pages:

1. Industry Overview
2. Fund Performance
3. Investor Analytics
4. SIP & Market Trends
5. NAV Detail

The dashboard presents key indicators, fund comparisons, investor trends, and NAV analysis.

## Key Project Outputs

- Cleaned datasets in CSV format.
- SQLite analytical database.
- EDA notebook and visualisations.
- Advanced analytics and risk reports.
- Mutual fund recommendation module.
- Interactive Power BI dashboard.
- Master pipeline for project execution.

## Limitations

- Analysis depends on the datasets supplied for the capstone.
- Historical performance does not guarantee future returns.
- Risk and return metrics depend on the available historical observations and calculation assumptions.
- The recommender is an analytical demonstration, not personalised financial advice.
- Live NAV retrieval is maintained separately and should be verified before using it for current investment decisions.

## Conclusion

This project demonstrates an end-to-end mutual fund analytics workflow, from data ingestion and cleaning to database management, exploratory analysis, risk evaluation, recommendation, and interactive dashboard development.

It brings multiple financial datasets together to support structured analysis of mutual fund performance and investor behaviour.

## Author

**Aadil Shaikh**

Bluestock Data Analyst Internship — Mutual Fund Analytics Capstone