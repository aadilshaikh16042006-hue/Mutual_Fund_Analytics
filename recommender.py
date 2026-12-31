
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"


def recommend_funds(risk_appetite):
    """Recommend funds."""
    risk_mapping = {
        "Low": ["Low"],
        "Moderate": ["Moderate", "Moderately High"],
        "High": ["High", "Very High"]
    }

    if risk_appetite not in risk_mapping:
        print("Invalid risk appetite. Choose Low, Moderate, or High.")
        return

    funds = pd.read_csv(DATA_DIR / "01_fund_master.csv")
    sharpe = pd.read_csv(REPORT_DIR / "fund_sharpe_values.csv")

    result = funds.merge(sharpe, on="amfi_code", how="inner")

    result = result[
        result["risk_category"].isin(risk_mapping[risk_appetite])
    ]

    result = result.sort_values(
        "sharpe_ratio", ascending=False
    ).head(3)

    print(f"\nTop 3 Funds for {risk_appetite} Risk Appetite\n")
    print(
        result[["scheme_name", "risk_category", "sharpe_ratio"]]
        .to_string(index=False)
    )


if __name__ == "__main__":
    recommend_funds("Moderate")
