
"""
Model artifact persistence and verification.

Research reference:
Tanhueco_Pillar5_Capstone.ipynb
Steps 4.4.3, 4.4.4 and 5.2

The generated artifact is retained locally.
The configuration and reconstruction code
are published for reproducibility.
"""

import json
from pathlib import Path
from hashlib import sha256

import pandas as pd

from src.data_preparation import (
    PROJECT_ROOT,
    TRAIN_START,
    TEST_START,
    load_dataset,
    prepare_dataset,
    split_dataset,
)

from src.recommendation import (
    CANDIDATE_ID,
    MODEL_NAME,
    PRIMARY_K,
    EVALUATION_K_VALUES,
    build_model,
    recommend,
)


# ==========================================================
# 1. Artifact paths
# ==========================================================

MODEL_DIR = PROJECT_ROOT / "models"

CONFIG_PATH = MODEL_DIR / "rep00_config.json"

ARTIFACT_PATH = MODEL_DIR / "rep00_artifact.json"


# ==========================================================
# 2. Locked configuration
# ==========================================================

def load_configuration(file_path=CONFIG_PATH):
    """Load and validate the selected model configuration."""

    with Path(file_path).open(
            "r", encoding="utf-8"
    ) as file:

        config = json.load(file)

    expected_configuration = {
        "ranking_score": "purchase_frequency",
        "ranking_direction": "descending",
        "secondary_ranking": "recency_days_ascending",
        "tie_breaker": "StockCode_string_ascending",
    }

    expected_fallback = {
        "method": "global_popularity",
        "score": "distinct_purchasing_customers",
        "preserve_native_ranking": True,
        "discovery_excludes_history": True,
    }

    checks = [
        config["artifact_schema_version"] == 1,

        config["candidate_id"] == CANDIDATE_ID,

        config["model_name"] == MODEL_NAME,

        config["configuration"]
        == expected_configuration,

        pd.Timestamp(
            config["history"]["start_inclusive"]
        ) == TRAIN_START,

        pd.Timestamp(
            config["history"]["end_exclusive"]
        ) == TEST_START,

        config["evaluation"]["primary_k"]
        == PRIMARY_K,

        tuple(config["evaluation"]["k_values"])
        == EVALUATION_K_VALUES,

        config["evaluation"]["selection_metric"]
        == "NDCG@10",

        config["fallback"] == expected_fallback,
        ]

    if not all(checks):
        raise ValueError(
            "Configuration differs from the locked model."
        )

    return config


# ==========================================================
# 3. Artifact serialization
# ==========================================================

def save_artifact(
        model,
        config,
        file_path=ARTIFACT_PATH
):
    """Save the inference-ready recommendation artifact."""

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    artifact = {
        "configuration": config,

        "customer_rankings": {
            str(customer): list(products)
            for customer, products
            in model["customer_rankings"].items()
        },

        "popularity_ranking": list(
            model["popularity_ranking"]
        ),
    }

    # Write to a temporary file before replacing
    # the destination artifact.
    temporary_path = file_path.with_suffix(".tmp")

    with temporary_path.open(
            "w", encoding="utf-8"
    ) as file:

        json.dump(
            artifact,
            file,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True
        )

    temporary_path.replace(file_path)

    return file_path


# ==========================================================
# 4. Artifact restoration
# ==========================================================

def load_artifact(file_path=ARTIFACT_PATH):
    """Restore rankings from the serialized artifact."""

    with Path(file_path).open(
            "r", encoding="utf-8"
    ) as file:

        artifact = json.load(file)

    config = load_configuration()

    if artifact["configuration"] != config:
        raise ValueError(
            "Artifact configuration mismatch."
        )

    customer_rankings = {
        float(customer): tuple(products)
        for customer, products
        in artifact["customer_rankings"].items()
    }

    popularity_ranking = tuple(
        artifact["popularity_ranking"]
    )

    return {
        "candidate_id": config["candidate_id"],
        "model_name": config["model_name"],
        "customer_rankings": customer_rankings,
        "popularity_ranking": popularity_ranking,
    }


# ==========================================================
# 5. Artifact fingerprint
# ==========================================================

def calculate_sha256(file_path):
    """Calculate the SHA-256 fingerprint of a file."""

    digest = sha256()

    with Path(file_path).open("rb") as file:

        for chunk in iter(
                lambda: file.read(65536), b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


# ==========================================================
# 6. Standalone execution
# ==========================================================

def main():

    config = load_configuration()

    raw_df = load_dataset()

    prepared_df = prepare_dataset(raw_df)

    train, validation, test = split_dataset(prepared_df)

    history = pd.concat(
        [train, validation],
        ignore_index=True
    )

    model = build_model(
        history,
        TEST_START
    )

    artifact_path = save_artifact(
        model,
        config
    )

    restored = load_artifact(artifact_path)

    # Compare the complete ranking dictionaries,
    # not merely a sample of customers.
    rankings_match = (
            model["customer_rankings"]
            == restored["customer_rankings"]
    )

    popularity_matches = (
            model["popularity_ranking"]
            == restored["popularity_ranking"]
    )

    # Verify recommendation behavior for the
    # original customer case study.
    recommendation_matches = []

    for task in ("primary", "discovery"):

        for use_fallback in (False, True):

            for k in EVALUATION_K_VALUES:

                original = recommend(
                    12347.0,
                    model["customer_rankings"],
                    model["popularity_ranking"],
                    k=k,
                    task=task,
                    use_fallback=use_fallback
                )

                reloaded = recommend(
                    12347.0,
                    restored["customer_rankings"],
                    restored["popularity_ranking"],
                    k=k,
                    task=task,
                    use_fallback=use_fallback
                )

                recommendation_matches.append(
                    original == reloaded
                )

    interaction_count = sum(
        len(products)
        for products
        in restored["customer_rankings"].values()
    )

    artifact_size = artifact_path.stat().st_size

    fingerprint = calculate_sha256(artifact_path)

    print("REP-00 MODEL ARTIFACT")
    print("=" * 60)

    print(f"Candidate: {restored['candidate_id']}")
    print(f"Artifact: {artifact_path.name}")

    print(
        f"Customers: "
        f"{len(restored['customer_rankings']):,}"
    )

    print(f"Interactions: {interaction_count:,}")

    print(
        f"Catalog products: "
        f"{len(restored['popularity_ranking']):,}"
    )

    print(f"Artifact size: {artifact_size:,} bytes")

    print(
        f"Artifact size: "
        f"{artifact_size / 1024**2:.4f} MiB"
    )

    print(f"SHA-256: {fingerprint}")

    # ======================================================
    # 7. Artifact verification
    # ======================================================

    checks = {
        "Locked configuration preserved":
            restored["candidate_id"] == CANDIDATE_ID,

        "Artifact exists and is nonempty":
            artifact_path.is_file()
            and artifact_size > 0,

        "Historical customer count":
            len(restored["customer_rankings"]) == 4082,

        "Historical interaction count":
            interaction_count == 232018,

        "Historical catalog count":
            len(restored["popularity_ranking"]) == 3623,

        "Complete customer rankings preserved":
            rankings_match,

        "Complete popularity ranking preserved":
            popularity_matches,

        "All 12 case-study round-trip comparisons":
            len(recommendation_matches) == 12
            and all(recommendation_matches),
    }

    print("\nARTIFACT VERIFICATION")
    print("=" * 60)

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'PASS' if passed else 'FAIL'}"
        )

    print(
        f"\nChecks passed: "
        f"{sum(checks.values())}/{len(checks)}"
    )

    if not all(checks.values()):

        raise RuntimeError(
            "Artifact verification failed."
        )


if __name__ == "__main__":
    main()
