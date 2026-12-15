
"""
Deterministic recommendation implementation.

Research reference:
Tanhueco_Pillar5_Capstone.ipynb
Steps 4.2, 4.4 and 4.5

Selected candidate: REP-00
Personalized Repeat-Purchase with optional
global popularity fallback.
"""

from itertools import islice
from numbers import Integral
from time import perf_counter

import pandas as pd

from src.data_preparation import (
    load_dataset,
    prepare_dataset,
    split_dataset,
    TEST_START,
)


# ==========================================================
# 1. Model configuration
# ==========================================================

CANDIDATE_ID = "REP-00"
MODEL_NAME = "Personalized Repeat-Purchase"

EVALUATION_K_VALUES = (5, 10, 20)
PRIMARY_K = 10


# ==========================================================
# 2. Historical interaction features
# ==========================================================

def build_interaction_features(history, reference_date):
    """Construct frequency and recency ranking features."""

    features = (
        history.groupby(
            ["CustomerID", "StockCode"],
            as_index=False
        )
        .agg(
            interaction_purchase_frequency=(
                "InvoiceNo", "nunique"
            ),
            last_purchase=("InvoiceDate", "max")
        )
    )

    features["interaction_recency_days"] = (
                                                   pd.Timestamp(reference_date)
                                                   - features["last_purchase"]
                                           ).dt.total_seconds() / 86400

    return features


# ==========================================================
# 3. Personalized repeat-purchase ranking
# ==========================================================

def build_repeat_purchase_rankings(interaction_features):
    """Construct deterministic customer-product rankings."""

    ranking = (
        interaction_features[
            [
                "CustomerID",
                "StockCode",
                "interaction_purchase_frequency",
                "interaction_recency_days",
            ]
        ]
        .assign(
            stockcode_sort_key=lambda df:
            df["StockCode"].astype(str)
        )
        .sort_values(
            by=[
                "CustomerID",
                "interaction_purchase_frequency",
                "interaction_recency_days",
                "stockcode_sort_key",
            ],
            ascending=[True, False, True, True],
            ignore_index=True
        )
        .drop(columns="stockcode_sort_key")
    )

    ranking.insert(
        1,
        "rank",
        ranking.groupby(
            "CustomerID",
            sort=False
        ).cumcount() + 1
    )

    return ranking


def build_customer_rankings(ranking):
    """Convert ranked interactions into ordered product lists."""

    return (
        ranking.groupby("CustomerID", sort=False)["StockCode"]
        .agg(tuple)
        .to_dict()
    )


# ==========================================================
# 4. Global popularity ranking
# ==========================================================

def build_global_popularity_ranking(history):
    """Rank products by distinct purchasing customer counts."""

    popularity = (
        history.groupby("StockCode", as_index=False)
        .agg(
            popularity_score=("CustomerID", "nunique")
        )
        .sort_values(
            ["popularity_score", "StockCode"],
            ascending=[False, True],
            ignore_index=True
        )
    )

    return tuple(popularity["StockCode"])


# ==========================================================
# 5. Recommendation generation
# ==========================================================

def validate_k(k):

    if (
            isinstance(k, bool)
            or not isinstance(k, Integral)
            or k <= 0
    ):
        raise ValueError("K must be a positive integer.")


def generate_popularity_recommendations(
        ranked_products,
        k,
        excluded_items=None,
        native_recommendations=None
):
    """Complete native recommendations using popularity."""

    validate_k(k)

    excluded = set(
        () if excluded_items is None else excluded_items
    )

    recommendations = []
    seen = set()

    if native_recommendations is not None:

        for product in native_recommendations:

            if product not in excluded and product not in seen:

                recommendations.append(product)
                seen.add(product)

                if len(recommendations) == k:
                    return tuple(recommendations)

    remaining = k - len(recommendations)

    eligible_products = (
        product for product in ranked_products
        if product not in excluded and product not in seen
    )

    recommendations.extend(
        islice(eligible_products, remaining)
    )

    return tuple(recommendations)


def recommend(
        customer_id,
        customer_rankings,
        popularity_ranking,
        k=PRIMARY_K,
        task="primary",
        use_fallback=False
):
    """Generate native or fallback recommendations."""

    validate_k(k)

    if task not in {"primary", "discovery"}:
        raise ValueError("Invalid recommendation task.")

    historical_products = customer_rankings.get(
        customer_id, ()
    )

    if task == "primary":

        native = historical_products[:k]
        excluded = set()

    else:

        # REP-00 cannot natively recommend unseen products.
        native = ()
        excluded = set(historical_products)

    if not use_fallback:
        return native

    return generate_popularity_recommendations(
        ranked_products=popularity_ranking,
        k=k,
        excluded_items=excluded,
        native_recommendations=native
    )


# ==========================================================
# 6. Model construction
# ==========================================================

def build_model(history, reference_date):
    """Construct REP-00 from historical transactions only."""

    reference_date = pd.Timestamp(reference_date)

    if not (history["InvoiceDate"] < reference_date).all():
        raise ValueError(
            "Historical transactions exceed the cutoff."
        )

    features = build_interaction_features(
        history,
        reference_date
    )

    ranking = build_repeat_purchase_rankings(features)

    customer_rankings = build_customer_rankings(ranking)

    popularity_ranking = build_global_popularity_ranking(
        history
    )

    return {
        "candidate_id": CANDIDATE_ID,
        "model_name": MODEL_NAME,
        "ranking": ranking,
        "customer_rankings": customer_rankings,
        "popularity_ranking": popularity_ranking,
    }


# ==========================================================
# 7. Standalone execution and verification
# ==========================================================

def main():

    raw_df = load_dataset()
    prepared_df = prepare_dataset(raw_df)

    train, validation, test = split_dataset(prepared_df)

    history = pd.concat(
        [train, validation],
        ignore_index=True
    )

    start = perf_counter()

    model = build_model(history, TEST_START)

    elapsed = perf_counter() - start

    ranking = model["ranking"]
    customer_rankings = model["customer_rankings"]
    popularity = model["popularity_ranking"]

    print("SELECTED RECOMMENDATION MODEL")
    print("=" * 50)

    print(f"Candidate: {model['candidate_id']}")
    print(f"Model: {model['model_name']}")
    print(f"Historical records: {len(history):,}")
    print(f"Ranked customers: {len(customer_rankings):,}")
    print(f"Ranked interactions: {len(ranking):,}")
    print(f"Catalog products: {len(popularity):,}")
    print(f"Construction time: {elapsed:.4f} seconds")

    # Reproduce the customer case study from Step 4.7.
    customer_id = 12347.0

    native_primary = recommend(
        customer_id,
        customer_rankings,
        popularity,
        k=10
    )

    native_discovery = recommend(
        customer_id,
        customer_rankings,
        popularity,
        k=10,
        task="discovery"
    )

    fallback_discovery = recommend(
        customer_id,
        customer_rankings,
        popularity,
        k=10,
        task="discovery",
        use_fallback=True
    )

    print("\nCUSTOMER CASE STUDY")
    print("=" * 50)

    print(f"Customer: {customer_id}")

    print("\nNative primary Top 10:")

    for rank, product in enumerate(native_primary, start=1):
        print(f"{rank:2d}. {product}")

    print("\nNative discovery:", native_discovery)
    print("Fallback discovery:", fallback_discovery)

    # Notebook Step 4.7 reference ranking.
    expected_primary = (
        "22375",
        "22727",
        "84558A",
        "21731",
        "22196",
        "22371",
        "22423",
        "22725",
        "20719",
        "21791",
    )

    historical_products = set(
        customer_rankings[customer_id]
    )

    catalog = set(popularity)

    checks = {
        "Selected candidate preserved":
            model["candidate_id"] == "REP-00",

        "Historical customer count":
            len(customer_rankings) == 4082,

        "Historical interaction count":
            len(ranking) == 232018,

        "Historical catalog count":
            len(popularity) == 3623,

        "History-only construction":
            (history["InvoiceDate"] < TEST_START).all(),

        "Unique customer-product interactions":
            not ranking.duplicated(
                ["CustomerID", "StockCode"]
            ).any(),

        "Case-study ranking reproduced":
            native_primary == expected_primary,

        "Native recommendations restricted to history":
            set(native_primary).issubset(
                historical_products
            ),

        "Native discovery remains empty":
            len(native_discovery) == 0,

        "Fallback discovery completes Top 10":
            len(fallback_discovery) == 10,

        "Discovery excludes historical purchases":
            set(fallback_discovery).isdisjoint(
                historical_products
            ),

        "Fallback recommendations are unique":
            len(fallback_discovery)
            == len(set(fallback_discovery)),

        "Fallback respects historical catalog":
            set(fallback_discovery).issubset(catalog),
    }

    print("\nREPRODUCIBILITY CHECKS")
    print("=" * 50)

    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    print(
        f"\nChecks passed: "
        f"{sum(checks.values())}/{len(checks)}"
    )

    if not all(checks.values()):
        raise RuntimeError(
            "Recommendation reproduction checks failed."
        )


if __name__ == "__main__":
    main()
