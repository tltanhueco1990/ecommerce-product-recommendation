
"""
Standalone recommendation evaluation.

Research reference:
Tanhueco_Pillar5_Capstone.ipynb
Steps 4.1, 4.4, 4.5 and 4.6

Reproduces the selected REP-00 candidate using
chronological evaluation and fixed-population
macro-averaged ranking metrics.
"""

from math import log2

import pandas as pd

from src.data_preparation import (
    PROJECT_ROOT,
    VALIDATION_START,
    TEST_START,
    load_dataset,
    prepare_dataset,
    split_dataset,
)

from src.recommendation import (
    CANDIDATE_ID,
    EVALUATION_K_VALUES,
    build_model,
    recommend,
    validate_k,
)


# ==========================================================
# 1. Evaluation population definitions
# ==========================================================

def build_recommendation_definitions(
        history_df,
        evaluation_df
):
    """Construct fixed evaluation populations."""

    catalog = set(history_df["StockCode"])

    customer_history = (
        history_df.groupby("CustomerID")["StockCode"]
        .agg(set)
        .to_dict()
    )

    evaluation_customers = set(
        evaluation_df["CustomerID"]
    )

    warm_customers = (
            evaluation_customers
            & set(customer_history)
    )

    cold_customers = (
            evaluation_customers
            - set(customer_history)
    )

    eligible_transactions = evaluation_df[
        evaluation_df["StockCode"].isin(catalog)
        & evaluation_df["CustomerID"].isin(warm_customers)
        ]

    primary_relevance = (
        eligible_transactions
        .groupby("CustomerID")["StockCode"]
        .agg(set)
        .to_dict()
    )

    discovery_relevance = {
        customer: products - customer_history[customer]
        for customer, products in primary_relevance.items()
    }

    discovery_relevance = {
        customer: products
        for customer, products in discovery_relevance.items()
        if products
    }

    new_catalog_products = (
            set(evaluation_df["StockCode"]) - catalog
    )

    return {
        "catalog": catalog,
        "customer_history": customer_history,
        "warm_customers": warm_customers,
        "cold_customers": cold_customers,
        "primary_relevance": primary_relevance,
        "discovery_relevance": discovery_relevance,
        "new_catalog_products": new_catalog_products,
    }


# ==========================================================
# 2. Customer-level ranking metrics
# ==========================================================

def calculate_ranking_metrics(
        recommended_items,
        relevant_items,
        k
):
    """Calculate binary-relevance ranking metrics."""

    validate_k(k)

    recommendations = list(recommended_items)
    relevant = set(relevant_items)

    if not relevant:
        raise ValueError(
            "Relevant product set cannot be empty."
        )

    if len(recommendations) != len(set(recommendations)):
        raise ValueError(
            "Duplicate recommendations detected."
        )

    top_k = recommendations[:k]

    relevance = [
        int(product in relevant)
        for product in top_k
    ]

    hits = sum(relevance)

    precision = hits / k
    recall = hits / len(relevant)

    dcg = sum(
        hit / log2(rank + 1)
        for rank, hit in enumerate(relevance, start=1)
    )

    ideal_count = min(k, len(relevant))

    idcg = sum(
        1 / log2(rank + 1)
        for rank in range(1, ideal_count + 1)
    )

    ndcg = dcg / idcg

    cumulative_hits = 0
    precision_sum = 0.0

    for rank, hit in enumerate(relevance, start=1):

        cumulative_hits += hit

        if hit:
            precision_sum += cumulative_hits / rank

    average_precision = precision_sum / ideal_count

    return {
        "Precision": precision,
        "Recall": recall,
        "NDCG": ndcg,
        "AP": average_precision,
    }


# ==========================================================
# 3. Fixed-population macro evaluation
# ==========================================================

def evaluate_macro_recommendations(
        model,
        definitions,
        stage,
        task,
        mode,
        k
):
    """Evaluate all eligible customers without exclusions."""

    validate_k(k)

    if task not in {"primary", "discovery"}:
        raise ValueError("Invalid evaluation task.")

    if mode not in {"native", "fallback"}:
        raise ValueError("Invalid recommendation mode.")

    relevance_by_customer = definitions[
        f"{task}_relevance"
    ]

    catalog = definitions["catalog"]

    customer_history = definitions["customer_history"]

    customer_count = len(relevance_by_customer)

    if customer_count == 0:
        raise ValueError("Empty evaluation population.")

    metric_records = []

    customers_with_any = 0
    customers_with_complete = 0

    recommended_catalog = set()

    for customer in sorted(relevance_by_customer):

        relevant = relevance_by_customer[customer]

        recommendations = recommend(
            customer_id=customer,
            customer_rankings=model["customer_rankings"],
            popularity_ranking=model["popularity_ranking"],
            k=k,
            task=task,
            use_fallback=(mode == "fallback")
        )

        recommended_set = set(recommendations)

        # Recommendation integrity checks.
        if len(recommendations) > k:
            raise ValueError("Recommendation cutoff exceeded.")

        if len(recommendations) != len(recommended_set):
            raise ValueError("Duplicate recommendations.")

        if not recommended_set.issubset(catalog):
            raise ValueError("Out-of-catalog recommendation.")

        if task == "discovery":

            if not recommended_set.isdisjoint(
                    customer_history[customer]
            ):
                raise ValueError(
                    "Discovery contains historical purchases."
                )

        if mode == "fallback":

            native = recommend(
                customer_id=customer,
                customer_rankings=model["customer_rankings"],
                popularity_ranking=model["popularity_ranking"],
                k=k,
                task=task,
                use_fallback=False
            )

            if recommendations[:len(native)] != native:
                raise ValueError(
                    "Fallback changed the native ranking."
                )

        metrics = calculate_ranking_metrics(
            recommendations,
            relevant,
            k
        )

        metric_records.append(metrics)

        customers_with_any += int(
            len(recommendations) > 0
        )

        customers_with_complete += int(
            len(recommendations) == k
        )

        recommended_catalog.update(recommendations)

    metrics_df = pd.DataFrame(metric_records)

    return {
        "Stage": stage,
        "Candidate_ID": CANDIDATE_ID,
        "Task": task,
        "Mode": mode,
        "K": k,
        "Customers": customer_count,
        "Precision": metrics_df["Precision"].mean(),
        "Recall": metrics_df["Recall"].mean(),
        "NDCG": metrics_df["NDCG"].mean(),
        "MAP": metrics_df["AP"].mean(),
        "Customers_With_Any": customers_with_any,
        "Customers_With_Complete": customers_with_complete,
        "Any_Coverage": (
                customers_with_any / customer_count
        ),
        "Complete_Coverage": (
                customers_with_complete / customer_count
        ),
        "Catalog_Coverage": (
                len(recommended_catalog) / len(catalog)
        ),
    }


# ==========================================================
# 4. Evaluation pipeline
# ==========================================================

def evaluate_stage(
        history,
        evaluation,
        reference_date,
        stage,
        modes=("native", "fallback")
):
    """Build and evaluate REP-00 for a temporal stage."""

    if not (
            history["InvoiceDate"] < reference_date
    ).all():
        raise ValueError("Historical cutoff violated.")

    if not (
            evaluation["InvoiceDate"] >= reference_date
    ).all():
        raise ValueError("Evaluation cutoff violated.")

    model = build_model(
        history,
        reference_date
    )

    definitions = build_recommendation_definitions(
        history,
        evaluation
    )

    results = []

    for mode in modes:

        for task in ("primary", "discovery"):

            for k in EVALUATION_K_VALUES:

                result = evaluate_macro_recommendations(
                    model=model,
                    definitions=definitions,
                    stage=stage,
                    task=task,
                    mode=mode,
                    k=k
                )

                results.append(result)

    return pd.DataFrame(results), definitions


# ==========================================================
# 5. Standalone execution
# ==========================================================

def main():

    raw_df = load_dataset()

    prepared_df = prepare_dataset(raw_df)

    train, validation, test = split_dataset(prepared_df)

    history = pd.concat(
        [train, validation],
        ignore_index=True
    )

    # Validation: training history only.
    validation_results, validation_definitions = (
        evaluate_stage(
            history=train,
            evaluation=validation,
            reference_date=VALIDATION_START,
            stage="validation",
            modes=("native",)
        )
    )

    # Independent test: training + validation history.
    test_results, test_definitions = evaluate_stage(
        history=history,
        evaluation=test,
        reference_date=TEST_START,
        stage="test"
    )

    results = pd.concat(
        [validation_results, test_results],
        ignore_index=True
    )

    print("EVALUATION POPULATIONS")
    print("=" * 60)

    for stage, definitions in (
            ("Validation", validation_definitions),
            ("Independent test", test_definitions),
    ):

        print(f"\n{stage}")

        print(
            "Warm customers:",
            len(definitions["warm_customers"])
        )

        print(
            "Cold customers:",
            len(definitions["cold_customers"])
        )

        print(
            "Primary eligible:",
            len(definitions["primary_relevance"])
        )

        print(
            "Discovery eligible:",
            len(definitions["discovery_relevance"])
        )

        print(
            "Historical catalog:",
            len(definitions["catalog"])
        )

        print(
            "New-to-catalog products:",
            len(definitions["new_catalog_products"])
        )

    print("\nRANKING EVALUATION")
    print("=" * 60)

    display_columns = [
        "Stage",
        "Task",
        "Mode",
        "K",
        "Customers",
        "Precision",
        "Recall",
        "NDCG",
        "MAP",
        "Complete_Coverage",
        "Catalog_Coverage",
    ]

    print(
        results[display_columns].to_string(
            index=False,
            float_format=lambda value: f"{value:.6f}"
        )
    )

    # Retrieve principal evaluation results.
    validation_primary = validation_results[
        (validation_results["Task"] == "primary")
        & (validation_results["K"] == 10)
        ].iloc[0]

    test_primary = test_results[
        (test_results["Task"] == "primary")
        & (test_results["Mode"] == "native")
        & (test_results["K"] == 10)
        ].iloc[0]

    native_discovery = test_results[
        (test_results["Task"] == "discovery")
        & (test_results["Mode"] == "native")
        ]

    fallback_results = test_results[
        test_results["Mode"] == "fallback"
        ]

    ndcg_change = (
            test_primary["NDCG"]
            - validation_primary["NDCG"]
    )

    print("\nPRIMARY SELECTION METRIC")
    print("=" * 60)

    print(
        "Validation NDCG@10:",
        f"{validation_primary['NDCG']:.12f}"
    )

    print(
        "Independent test NDCG@10:",
        f"{test_primary['NDCG']:.12f}"
    )

    print(
        "Absolute NDCG change:",
        f"{ndcg_change:.12f}"
    )

    # ======================================================
    # 6. Notebook-based reproducibility checks
    # ======================================================

    tolerance = 1e-9

    native_primary = (
        test_results[
            (test_results["Task"] == "primary")
            & (test_results["Mode"] == "native")
            ]
        .sort_values("K")
    )

    checks = {
        "Validation primary population":
            len(validation_definitions["primary_relevance"])
            == 1133,

        "Validation discovery population":
            len(validation_definitions["discovery_relevance"])
            == 1053,

        "Test primary population":
            len(test_definitions["primary_relevance"])
            == 1374,

        "Test discovery population":
            len(test_definitions["discovery_relevance"])
            == 1264,

        "Test cold-start population":
            len(test_definitions["cold_customers"]) == 253,

        "Test warm-start population":
            len(test_definitions["warm_customers"]) == 1375,

        "Test new-to-catalog products":
            len(test_definitions["new_catalog_products"])
            == 37,

        "Validation NDCG reproduced":
            abs(
                validation_primary["NDCG"]
                - 0.2898323725441096
            ) < tolerance,

        "Independent test NDCG reproduced":
            abs(
                test_primary["NDCG"]
                - 0.3177171776944233
            ) < tolerance,

        "Native primary complete-list counts":
            tuple(native_primary["Customers_With_Complete"])
            == (1333, 1264, 1122),

        "Native discovery metrics remain zero":
            (
                    native_discovery[
                        ["Precision", "Recall", "NDCG", "MAP"]
                    ] == 0
            ).all().all(),

        "Native discovery coverage remains zero":
            (native_discovery["Any_Coverage"] == 0).all(),

        "Fallback complete coverage":
            (fallback_results["Complete_Coverage"] == 1).all(),

        "All ranking metrics within valid bounds":
            (
                    results[
                        ["Precision", "Recall", "NDCG", "MAP"]
                    ].ge(-tolerance).all().all()
                    and
                    results[
                        ["Precision", "Recall", "NDCG", "MAP"]
                    ].le(1 + tolerance).all().all()
            ),

        "Expected evaluation record count":
            len(results) == 18,
    }

    verification = pd.DataFrame([
        {"Check": name, "Passed": bool(passed)}
        for name, passed in checks.items()
    ])

    print("\nREPRODUCIBILITY CHECKS")
    print("=" * 60)

    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    print(
        f"\nChecks passed: "
        f"{sum(checks.values())}/{len(checks)}"
    )

    if not all(checks.values()):
        raise RuntimeError(
            "Evaluation reproduction checks failed."
        )

    # ======================================================
    # 7. Export reproducibility evidence
    # ======================================================

    output_dir = (
            PROJECT_ROOT / "reports" / "evaluation"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        output_dir / "rep00_evaluation.csv",
        index=False
    )

    verification.to_csv(
        output_dir / "rep00_verification.csv",
        index=False
    )

    print("\nEVIDENCE EXPORTED")
    print("=" * 60)

    print("reports/evaluation/rep00_evaluation.csv")
    print("reports/evaluation/rep00_verification.csv")


if __name__ == "__main__":
    main()
