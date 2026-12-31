
"""
Master execution pipeline for the Bluestock Mutual Fund Analytics project.

Execution order:
1. Data cleaning
2. Database creation and loading
3. SQL query verification
4. Exploratory Data Analysis
5. Advanced Analytics and Risk Metrics
"""

import subprocess
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent

PIPELINE_STEPS = [
    ("Data Cleaning", "src/data_cleaning.py"),
    ("Database Creation", "src/database.py"),
    ("SQL Verification", "src/test_queries.py"),
    ("Exploratory Data Analysis", "src/eda.py"),
    ("Advanced Analytics", "src/advanced_analytics.py"),
]


def run_step(step_name, script_path):
    """Execute one project script and stop if it fails."""

    full_path = PROJECT_DIR / script_path

    if not full_path.exists():
        raise FileNotFoundError(
            f"Required script not found: {full_path}"
        )

    print("\n" + "=" * 65)
    print(f"RUNNING: {step_name}")
    print("=" * 65)

    subprocess.run(
        [sys.executable, str(full_path)],
        cwd=PROJECT_DIR,
        check=True
    )

    print(f"\nCOMPLETED: {step_name}")


def main():
    """Execute all project pipeline stages in order."""

    print("\nBLUESTOCK MUTUAL FUND ANALYTICS")
    print("MASTER EXECUTION PIPELINE")

    try:
        for step_name, script_path in PIPELINE_STEPS:
            run_step(step_name, script_path)

        print("\n" + "=" * 65)
        print("ALL PIPELINE STEPS COMPLETED SUCCESSFULLY!")
        print("=" * 65)

    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print("\nPIPELINE FAILED!")
        print(error)
        sys.exit(1)


if __name__ == "__main__":
    main()
