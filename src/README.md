
# Reusable Source Code

This directory contains the standalone Python
implementation of the selected REP-00 recommendation
system developed in the capstone research notebook.

## 1. Environment

The standalone implementation was locally tested
using Python 3.13.14 on Windows.

Install the required dependencies from the
repository root:

```bash
python -m pip install -r requirements.txt
```

## 2. Dataset

Download the Online Retail dataset from the UCI
Machine Learning Repository.

Place the original Excel file at:

`data/raw/online retail.xlsx`

Refer to [Dataset Documentation](../data/README.md)
for provenance, preprocessing and temporal partitions.

## 3. Module Responsibilities

| Module | Responsibility |
|---|---|
| data_preparation.py | Dataset preparation and temporal partitioning |
| recommendation.py | REP-00 construction and recommendation generation |
| evaluation.py | Chronological ranking evaluation and evidence export |
| model_artifact.py | Model serialization, restoration and verification |
| experiment_tracking.py | Retrospective MLflow registration of historical evaluation evidence |

## 4. Execution Order

Execute the following commands from the repository root:

```bash
python -m src.data_preparation
python -m src.recommendation
python -m src.evaluation
python -m src.model_artifact
```

### Historical Experiment Tracking

The historical evaluation results can be
registered in MLflow using:

```bash
python -m pip install -r requirements-dev.txt
python -m src.experiment_tracking
```

This process imports existing evaluation
evidence rather than executing new model
training experiments.

Refer to the [Deployment Guide](../docs/deployment.md)
for operational context and limitations.

## 5. Verified Local Results

| Module | Checks Passed |
|---|---:|
| Data preparation | 9/9 |
| Recommendation | 13/13 |
| Evaluation | 15/15 |
| Model artifact | 8/8 |
| Total | 45/45 |

The selected model reproduced the original notebook's
native primary NDCG@10 results within a numerical
tolerance of 1e-9.

- Validation: 0.289832372544
- Independent test: 0.317717177694

## 6. Generated Outputs

Evaluation evidence:

- reports/evaluation/rep00_evaluation.csv
- reports/evaluation/rep00_verification.csv

Local inference artifact:

- models/rep00_artifact.json

The generated artifact is excluded from Git because
it contains customer-level purchase associations.

## 7. Reproducibility Scope

The standalone modules reproduce the selected REP-00
methodology and its principal evaluation findings.

The complete comparative experiments, exploratory
analyses and governance assessments remain documented
in the original capstone notebook.

The standalone verification results do not establish
production readiness, commercial effectiveness or
formal standards conformity.

Independent clean-environment reproduction remains
to be demonstrated.

The deployed application and optional GenAI
explanation components are maintained separately
in the app/ directory.

Refer to:

- [Deployment Guide](../docs/deployment.md)
- [GenAI Integration Guide](../docs/genai.md)