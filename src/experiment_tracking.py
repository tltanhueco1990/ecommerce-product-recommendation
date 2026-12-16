# ============================================================
# REP-00 Experiment Tracking
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import json
from pathlib import Path

import mlflow
import pandas as pd

from src.model_artifact import calculate_sha256

# ============================================================
# 1. Experiment configuration
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

EVALUATION_PATH = (
        PROJECT_ROOT / "reports/evaluation/rep00_evaluation.csv"
)

VERIFICATION_PATH = (
        PROJECT_ROOT / "reports/evaluation/rep00_verification.csv"
)

CONFIG_PATH = (
        PROJECT_ROOT / "models/rep00_config.json"
)

ARTIFACT_PATH = (
        PROJECT_ROOT / "models/rep00_artifact.json"
)

TRACKING_URI = "sqlite:///mlflow.db"

EXPERIMENT_NAME = "REP-00 Historical Evaluation"

METRIC_COLUMNS = [
    "Customers",
    "Precision",
    "Recall",
    "NDCG",
    "MAP",
    "Customers_With_Any",
    "Customers_With_Complete",
    "Any_Coverage",
    "Complete_Coverage",
    "Catalog_Coverage",
]

# ============================================================
# 2. Load existing research evidence
# ============================================================

def load_evidence():
    """Load previously generated evaluation evidence."""

    evaluation = pd.read_csv(EVALUATION_PATH)

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        configuration = json.load(file)

    artifact_sha256 = calculate_sha256(ARTIFACT_PATH)

    return evaluation, configuration, artifact_sha256


# ============================================================
# 3. Register historical evaluation results
# ============================================================

def register_experiments():
    """Import recorded research results into MLflow."""

    evaluation, configuration, artifact_sha256 = (
        load_evidence()
    )

    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)

    registered_runs = 0

    for _, row in evaluation.iterrows():

        run_name = (
            f"{row['Candidate_ID']}_"
            f"{row['Stage']}_"
            f"{row['Task']}_"
            f"{row['Mode']}_"
            f"K{row['K']}"
        )

        with mlflow.start_run(run_name=run_name):

            mlflow.log_params({
                "candidate_id": row["Candidate_ID"],
                "model_name": configuration["model_name"],
                "stage": row["Stage"],
                "task": row["Task"],
                "mode": row["Mode"],
                "k": int(row["K"]),
                "artifact_sha256": artifact_sha256,
            })

            mlflow.log_params(
                configuration["configuration"]
            )

            for column in METRIC_COLUMNS:

                if pd.notna(row[column]):

                    mlflow.log_metric(
                        column,
                        float(row[column]),
                    )

            mlflow.set_tags({
                "project": "AIM PGDAIML Pillar 5",
                "evidence_type": "historical_evaluation",
                "execution_type": "retrospective_import",
                "training_executed": "false",
                "deployment_scope": "local_research_prototype",
            })

            mlflow.log_artifact(
                str(CONFIG_PATH),
                artifact_path="configuration",
            )

            mlflow.log_artifact(
                str(EVALUATION_PATH),
                artifact_path="evaluation",
            )

            mlflow.log_artifact(
                str(VERIFICATION_PATH),
                artifact_path="verification",
            )

            registered_runs += 1

            print(f"Registered: {run_name}")

    print(
        f"\nTotal historical evaluation runs registered: "
        f"{registered_runs}"
    )


# ============================================================
# 4. Local execution
# ============================================================

if __name__ == "__main__":
    register_experiments()