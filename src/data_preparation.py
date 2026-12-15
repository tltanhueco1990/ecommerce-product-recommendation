
"""
Data preparation for the eCommerce Product Recommendation System.

Research reference:
Tanhueco_Pillar5_Capstone.ipynb
Steps 2, 3 and 4.1

Preserves the corrected merchandise eligibility rules
and chronological evaluation boundaries.
"""

from pathlib import Path

import pandas as pd


# ==========================================================
# 1. Project configuration
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_PATH = (
        PROJECT_ROOT / "data" / "raw" / "online retail.xlsx"
)

TRAIN_START = pd.Timestamp("2010-12-01")
VALIDATION_START = pd.Timestamp("2011-10-10")
TEST_START = pd.Timestamp("2011-11-10")
TEST_END = pd.Timestamp("2011-12-10")


# Final non-merchandise exclusions from Notebook V7.
NON_PRODUCT_CODES = [
    "POST",
    "DOT",
    "M",
    "m",
    "D",
    "S",
    "BANK CHARGES",
    "AMAZONFEE",
    "CRUK",
    "B",
    "C2",
]


# ==========================================================
# 2. Dataset loading
# ==========================================================

def load_dataset(file_path=RAW_DATA_PATH):
    """Load the original Online Retail Excel dataset."""

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    return pd.read_excel(
        file_path,
        engine="openpyxl"
    )


# ==========================================================
# 3. Merchandise data preparation
# ==========================================================

def prepare_dataset(raw_df):
    """Apply the corrected research eligibility rules."""

    # Preserve the original source dataset.
    df_work = raw_df.copy()

    # Remove exact duplicate records.
    df_work = df_work.drop_duplicates().copy()

    # Construct the corrected merchandise population.
    df_recommendation = df_work[
        df_work["CustomerID"].notna()
        & ~df_work["InvoiceNo"].astype(str).str.startswith("C")
        & (df_work["Quantity"] > 0)
        & ~df_work["StockCode"].isin(NON_PRODUCT_CODES)
        ].copy()

    # Standardize identifiers for downstream ranking.
    df_recommendation["StockCode"] = (
        df_recommendation["StockCode"].astype(str)
    )

    df_recommendation["InvoiceDate"] = pd.to_datetime(
        df_recommendation["InvoiceDate"]
    )

    return df_recommendation


# ==========================================================
# 4. Chronological partitioning
# ==========================================================

def split_dataset(df):
    """Create non-overlapping temporal partitions."""

    train = df[
        (df["InvoiceDate"] >= TRAIN_START)
        & (df["InvoiceDate"] < VALIDATION_START)
        ].copy()

    validation = df[
        (df["InvoiceDate"] >= VALIDATION_START)
        & (df["InvoiceDate"] < TEST_START)
        ].copy()

    test = df[
        (df["InvoiceDate"] >= TEST_START)
        & (df["InvoiceDate"] < TEST_END)
        ].copy()

    return train, validation, test


# ==========================================================
# 5. Dataset summary
# ==========================================================

def summarize_dataset(df):
    """Calculate descriptive dataset statistics."""

    return {
        "Records": len(df),
        "Customers": df["CustomerID"].nunique(),
        "Products": df["StockCode"].nunique(),
        "Invoices": df["InvoiceNo"].nunique(),
        "Merchandise value (GBP)": (
                df["Quantity"] * df["UnitPrice"]
        ).sum(),
    }


# ==========================================================
# 6. Standalone execution
# ==========================================================

def main():

    raw_df = load_dataset()
    prepared_df = prepare_dataset(raw_df)

    train, validation, test = split_dataset(prepared_df)

    history = pd.concat(
        [train, validation],
        ignore_index=True
    )

    print("DATA PREPARATION SUMMARY")
    print("=" * 50)

    print(f"Original records: {len(raw_df):,}")
    print(
        f"Deduplicated records: "
        f"{len(raw_df.drop_duplicates()):,}"
    )

    print("\nCorrected merchandise dataset:")

    for name, value in summarize_dataset(prepared_df).items():
        print(f"{name}: {value:,.2f}")

    print("\nTEMPORAL PARTITIONS")
    print("=" * 50)

    print(f"Training records: {len(train):,}")
    print(f"Validation records: {len(validation):,}")
    print(f"Test records: {len(test):,}")
    print(f"Combined historical records: {len(history):,}")

    historical_value = (
            history["Quantity"] * history["UnitPrice"]
    ).sum()

    print(
        f"Historical merchandise value: "
        f"GBP {historical_value:,.2f}"
    )

    print("\nREPRODUCIBILITY CHECKS")
    print("=" * 50)

    checks = {
        "Original record count":
            len(raw_df) == 541909,

        "Deduplicated record count":
            len(raw_df.drop_duplicates()) == 536641,

        "Corrected merchandise record count":
            len(prepared_df) == 391187,

        "Training record count":
            len(train) == 275608,

        "Validation record count":
            len(validation) == 52821,

        "Test record count":
            len(test) == 62758,

        "Complete partition reconciliation":
            len(train) + len(validation) + len(test)
            == len(prepared_df),

        "Non-merchandise exclusion":
            not prepared_df["StockCode"]
            .isin(NON_PRODUCT_CODES).any(),

        "Historical monetary reconciliation":
            abs(historical_value - 7439984.653) < 0.01,
    }

    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    print(
        f"\nChecks passed: "
        f"{sum(checks.values())}/{len(checks)}"
    )

    if not all(checks.values()):
        raise RuntimeError(
            "Dataset reproduction checks failed."
        )


if __name__ == "__main__":
    main()
