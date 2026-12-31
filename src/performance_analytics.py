
from pathlib import Path
import json

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
NOTEBOOK_DIR = BASE_DIR / "notebooks"

REPORT_DIR.mkdir(exist_ok=True)
NOTEBOOK_DIR.mkdir(exist_ok=True)


# Available benchmark mappings.
BENCHMARK_MAP = {
    "NIFTY 100 TRI": "NIFTY100",
    "BSE 250 SmallCap TRI": "BSE_SMALLCAP",
    "CRISIL Dynamic Gilt Index": "CRISIL_GILT",
    "NIFTY Midcap 150 TRI": "NIFTY_MIDCAP150",
    "NIFTY 500 TRI": "NIFTY500",
    "CRISIL Liquid Fund AI Index": "CRISIL_LIQUID",
    "NIFTY 50 TRI": "NIFTY50",
    "NIFTY50 TRI": "NIFTY50",
}


def load_data():
    """Load cleaned fund, NAV, benchmark and performance datasets."""
    funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")
    nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
    benchmarks = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv")
    performance = pd.read_csv(
        DATA_DIR / "07_scheme_performance.csv"
    )

    nav["date"] = pd.to_datetime(nav["date"])
    benchmarks["date"] = pd.to_datetime(benchmarks["date"])

    return funds, nav, benchmarks, performance


def calculate_metrics(funds, nav, benchmarks, performance):
    """Calculate fund performance, risk and benchmark Beta metrics."""
    nav = nav.sort_values(["amfi_code", "date"]).copy()
    benchmarks = benchmarks.sort_values(
        ["index_name", "date"]
    ).copy()

    nav["fund_return"] = (
        nav.groupby("amfi_code")["nav"].pct_change()
    )

    benchmarks["benchmark_return"] = (
        benchmarks.groupby("index_name")[
            "close_value"
        ].pct_change()
    )

    metrics = []

    for code, group in nav.groupby("amfi_code"):
        returns = group["fund_return"].dropna()

        if len(returns) < 2:
            continue

        daily_mean = returns.mean()
        daily_std = returns.std()

        annualised_return = daily_mean * 252 * 100
        annualised_volatility = daily_std * np.sqrt(252) * 100

        sharpe = (
            daily_mean / daily_std * np.sqrt(252)
            if daily_std > 0 else np.nan
        )

        var_95 = np.percentile(returns, 5)
        cvar_95 = returns[returns <= var_95].mean()

        fund_info = funds[funds["amfi_code"] == code]

        if fund_info.empty:
            continue

        fund = fund_info.iloc[0]
        benchmark_label = fund.get("benchmark", "")
        benchmark_name = BENCHMARK_MAP.get(benchmark_label)

        calculated_beta = np.nan
        correlation = np.nan
        observations = 0

        if benchmark_name is not None:
            benchmark_data = benchmarks[
                benchmarks["index_name"] == benchmark_name
            ][["date", "benchmark_return"]]

            fund_data = group[
                ["date", "fund_return"]
            ]

            aligned = fund_data.merge(
                benchmark_data,
                on="date",
                how="inner"
            ).dropna()

            observations = len(aligned)

            if observations >= 2:
                benchmark_variance = (
                    aligned["benchmark_return"].var()
                )

                if benchmark_variance > 0:
                    calculated_beta = (
                        aligned["fund_return"].cov(
                            aligned["benchmark_return"]
                        ) / benchmark_variance
                    )

                    correlation = aligned[
                        "fund_return"
                    ].corr(aligned["benchmark_return"])

        metrics.append({
            "amfi_code": code,
            "scheme_name": fund["scheme_name"],
            "benchmark": benchmark_name or "Unavailable",
            "annualised_mean_return_pct": annualised_return,
            "annualised_volatility_pct": annualised_volatility,
            "calculated_sharpe_ratio": sharpe,
            "daily_var_95_pct": var_95 * 100,
            "daily_cvar_95_pct": cvar_95 * 100,
            "calculated_beta": calculated_beta,
            "benchmark_correlation": correlation,
            "beta_observations": observations,
        })

    metrics_df = pd.DataFrame(metrics)

    supplied = performance[
        ["amfi_code", "beta", "sharpe_ratio"]
    ].rename(columns={
        "beta": "supplied_beta",
        "sharpe_ratio": "supplied_sharpe_ratio"
    })

    metrics_df = metrics_df.merge(
        supplied,
        on="amfi_code",
        how="left"
    )

    metrics_df["beta_difference"] = (
        metrics_df["calculated_beta"]
        - metrics_df["supplied_beta"]
    ).abs()

    # A 0.10 difference is used as a review threshold,
    # not as proof that either Beta value is correct.
    metrics_df["beta_review_status"] = np.select(
        [
            metrics_df["calculated_beta"].isna(),
            metrics_df["beta_difference"] <= 0.10
        ],
        [
            "Benchmark unavailable",
            "Close - review still required"
        ],
        default="Large difference - investigate"
    )

    return metrics_df


def create_notebook():
    """Create the dedicated performance analytics notebook."""
    cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# Mutual Fund Performance Analytics\n",
                "## Bluestock Data Analyst Capstone\n\n",
                "This notebook calculates annualised performance, "
                "volatility, Sharpe Ratio, historical VaR, CVaR "
                "and benchmark Beta for the available schemes.\n\n",
                "**Risk-free rate assumption:** 0%.\n\n",
                "**Annualisation factor:** 252 trading days.\n\n",
                "Beta comparisons are validation checks, not "
                "automatic replacements of supplied values."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "from pathlib import Path\n",
                "import pandas as pd\n",
                "from src.performance_analytics import run_analysis\n",
                "\n",
                "metrics = run_analysis()\n",
                "metrics.head(10)"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Beta Validation\n\n",
                "Calculated Beta uses aligned daily fund and "
                "benchmark returns. Unavailable benchmark mappings "
                "are reported rather than substituted."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "beta_report = pd.read_csv("
                "'reports/beta_validation.csv')\n",
                "display(beta_report.head(15))\n",
                "\n",
                "print(beta_report['beta_review_status']"
                ".value_counts(dropna=False))"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Performance Metrics\n\n",
                "- Annualised mean return = daily mean × 252.\n",
                "- Annualised volatility = daily standard deviation "
                "× square root of 252.\n",
                "- Sharpe Ratio = annualised mean / annualised "
                "volatility, assuming zero risk-free rate.\n",
                "- Historical VaR = 5th percentile of daily returns.\n",
                "- Historical CVaR = average return at or below "
                "the 5th percentile.\n",
                "- Beta = covariance of fund and benchmark returns "
                "/ variance of benchmark returns."
            ]
        }
    ]

    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }

    path = NOTEBOOK_DIR / "Performance_Analytics.ipynb"

    with path.open("w", encoding="utf-8") as file:
        json.dump(notebook, file, indent=2)


def run_analysis():
    """Generate performance metrics and Beta validation reports."""
    funds, nav, benchmarks, performance = load_data()

    metrics = calculate_metrics(
        funds,
        nav,
        benchmarks,
        performance
    )

    metrics.to_csv(
        REPORT_DIR / "performance_metrics.csv",
        index=False
    )

    beta_columns = [
        "amfi_code",
        "scheme_name",
        "benchmark",
        "supplied_beta",
        "calculated_beta",
        "beta_difference",
        "benchmark_correlation",
        "beta_observations",
        "beta_review_status"
    ]

    beta_report = metrics[beta_columns].copy()

    beta_report.to_csv(
        REPORT_DIR / "beta_validation.csv",
        index=False
    )

    print("Performance metrics created.")
    print("Beta validation report created.")
    print("Schemes analysed:", len(metrics))
    print(
        "Calculated Beta:",
        metrics["calculated_beta"].notna().sum()
    )
    print(
        "Unavailable benchmark:",
        metrics["calculated_beta"].isna().sum()
    )

    return metrics


if __name__ == "__main__":
    run_analysis()
    create_notebook()
    print("Performance analytics completed.")

