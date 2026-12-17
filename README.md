# eCommerce Product Recommendation System

An applied research project investigating product
recommendations using historical customer purchase
patterns from the UCI Online Retail dataset.

Developed as a capstone project for the Postgraduate
Diploma in Artificial Intelligence and Machine Learning (PGDAIML) at the Asian Institute of Management (AIM).

## 1. Project Overview

This project investigates how historical transaction
data can support personalized product recommendations
for an eCommerce retailer.

The research distinguishes between two recommendation
objectives:

- Primary: Subsequent-period product recommendations,
  including previously purchased products.
- Secondary: Discovery of previously unpurchased
  products within the historical catalog.

The system uses implicit purchase feedback rather
than explicit customer ratings.

## 2. Research Objectives

- Understand customer purchasing behavior.
- Prepare and analyze historical transaction data.
- Compare baseline and machine learning approaches.
- Select a recommendation model using chronological
  validation and ranking metrics.
- Evaluate the selected model on an independent
  temporal test partition.
- Assess explainability, reliability, fairness,
  risks and governance considerations.
- Provide reproducible research and reusable code.

## 3. Dataset

The project uses the Online Retail dataset from the
UCI Machine Learning Repository.

| Dataset characteristic        |            Value |
|-------------------------------|-----------------:|
| Original transaction records  |          541,909 |
| Deduplicated records          |          536,641 |
| Corrected merchandise records |          391,187 |
| Customers                     |            4,335 |
| Products                      |            3,660 |
| Invoices                      |           18,405 |
| Merchandise value             | GBP 8,737,227.64 |

Dataset source:
https://archive.ics.uci.edu/dataset/352/online+retail

DOI:
https://doi.org/10.24432/C5BW33

Refer to [Dataset Documentation](data/README.md)
for preprocessing and data governance details.

## 4. Research Methodology

The research follows chronological partitioning
to preserve the temporal ordering of historical
and subsequent-period transactions.

| Partition                | Records |
|--------------------------|--------:|
| Training                 | 275,608 |
| Validation               |  52,821 |
| Independent test         |  62,758 |
| Combined historical data | 328,429 |

Five recommendation families were investigated:

- Global Popularity
- Personalized Repeat-Purchase
- Item-Based Collaborative Filtering
- Implicit Matrix Factorization
- Association Rule Mining

A total of 37 candidate configurations were
evaluated during model selection.

The principal selection metric was native primary
NDCG@10.

## 5. Selected Recommendation Model

The selected candidate is REP-00:
Personalized Repeat-Purchase.

REP-00 ranks historically purchased products using:

1. Purchase frequency in descending order.
2. Recency in ascending order.
3. StockCode in ascending string order.

The candidate was selected based on its validation
performance rather than an assumption that more
complex models would necessarily perform better.

The selected approach is a deterministic,
history-based recommendation method.

## 6. Principal Research Findings

### Ranking Performance

| Metric                            |         Result |
|-----------------------------------|---------------:|
| Validation native primary NDCG@10 | 0.289832372544 |
| Test native primary NDCG@10       | 0.317717177694 |
| Absolute difference               | 0.027884805150 |

The independent test result represents offline
ranking performance, not demonstrated commercial
uplift.

### Recommendation Coverage

| Task      | Native Top-10 | Fallback Top-10 |
|-----------|--------------:|----------------:|
| Primary   |        91.99% |            100% |
| Discovery |            0% |            100% |

Coverage is measured within the respective eligible
evaluation populations.

The popularity fallback improves list completeness
but does not establish personalized discovery.

### Structural Limitations

- Historical interaction sparsity: 98.43%.
- Independent test cold-start customers: 253.
- Cold-start share: 15.54%.
- Native discovery is unavailable under REP-00.
- Popularity fallback increases product exposure
  concentration.
- Protected demographic attributes are unavailable.

## 7. Responsible AI and Governance

The research investigates:

- Intrinsic recommendation explainability.
- Temporal evaluation integrity.
- Model limitations and reliability.
- Behavioral recommendation disparities.
- Product exposure concentration.
- AI and information security risks.
- Selected standards-based governance criteria.

Six standards and guidance references inform the governance assessment:

- ISO/IEC 42001
- ISO/IEC 23894
- ISO/IEC 25010
- ISO/IEC TR 24027
- ISO 31000
- ISO/IEC 27001

The assessment is research-specific and does not
constitute certification or a formal conformity audit.

## 8. Repository Structure

ecommerce-product-recommendation/
|
|-- .github/
|   `-- workflows/
|       `-- ci.yaml
|-- app/
|   |-- static/
|   |-- templates/
|   `-- Application and GenAI modules
|-- configs/
|   `-- deployment.yaml
|-- data/
|   |-- raw/
|   |-- interim/
|   |-- processed/
|   `-- README.md
|-- demo/
|-- docs/
|   |-- deployment.md
|   `-- genai.md
|-- models/
|   |-- rep00_config.json
|   `-- README.md
|-- notebooks/
|   |-- Tanhueco_Pillar5_Capstone.ipynb
|   `-- README.md
|-- presentations/
|-- reports/
|   |-- evaluation/
|   |-- governance/
|   |-- Tanhueco_Pillar5_Final_Report.pdf
|   `-- README.md
|-- src/
|-- tests/
|-- Dockerfile
|-- requirements.txt
|-- requirements-notebook.txt
|-- requirements-deployment.txt
|-- requirements-dev.txt
|-- .dockerignore
|-- .gitignore
`-- README.md

Raw datasets and generated customer-level model
artifacts are retained locally and excluded from Git.

## 9. Reproducibility

The standalone implementation was locally tested
using Python 3.13.14 on Windows.

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Prepare the Dataset

Download the original Online Retail Excel dataset
and place it at:

`data/raw/online retail.xlsx`

### Execute the Standalone Modules

From the repository root:

```bash
python -m src.data_preparation
python -m src.recommendation
python -m src.evaluation
python -m src.model_artifact
```

### Local Verification Results

| Module           | Checks Passed |
|------------------|--------------:|
| Data preparation |           9/9 |
| Recommendation   |         13/13 |
| Evaluation       |         15/15 |
| Model artifact   |           8/8 |
| Total            |         45/45 |

The standalone implementation reproduced the
principal notebook evaluation metrics within
a numerical tolerance of 1e-9.

The complete experimental workflow remains
documented in the research notebook.

Independent clean-environment reproduction
has not yet been demonstrated.

### Local Deployment and MLOps

Application version: 1.1.0
Previous verified deployment baseline: 1.0.0

The selected REP-00 model is available through
a locally deployed FastAPI application with
an interactive recommendation interface.

Deployment capabilities include:

- REST API and interactive API documentation.
- Native and fallback recommendation modes.
- YAML-driven deployment configuration.
- SHA-256 artifact integrity verification.
- Operational monitoring.
- MLflow historical experiment tracking.
- Docker containerization.
- GitHub Actions continuous integration.
- Version management and rollback procedures.

#### Start the Application

After preparing the historical model artifact:

```bash
python -m pip install -r requirements-deployment.txt
python -m app.main
```

Application dashboard:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Operational metrics:

http://127.0.0.1:8000/api/metrics

#### Deployment Verification

#### Deployment Verification

| Verification activity | Result |
|---|---|
| Version 1.0.0 local automated tests | 45 passed |
| Version 1.1.0 local automated tests | 86 passed |
| Ruff application and test checks | Passed |
| Version 1.0.0 GitHub Actions CI | Passed |
| Version 1.0.0 Docker deployment | Verified |
| Version 1.1.0 Docker deployment | Verified |
| Historical MLflow records | 18 registered |
| Hosted GenAI inference | Verified |
| Deterministic explanation recovery | Verified |

Local testing reported one existing dependency
deprecation warning.

MLflow records represent retrospective imports
of historical evaluation results.

The deployment preserves the original REP-00
ranking logic and selected model configuration.

Refer to the [Deployment Guide](docs/deployment.md)
and [GenAI Integration Guide](docs/genai.md)
for configuration, deployment, monitoring,
verification and recovery procedures.

Remote CI verifies artifact-independent behavior.
Full independent reproduction of the historical
research workflow remains unverified.

## Generative AI Integration

Version 1.1.0 introduces optional evidence-grounded
explanations using OpenAI GPT-OSS 20B through
Cloudflare Workers AI.

REP-00 retains exclusive recommendation authority.

The GenAI layer organizes approved explanatory
statements without modifying product selection
or ranking.

The application supports deterministic recovery,
output validation, opt-in inference and aggregate
resource consumption monitoring.

See the [GenAI Integration Guide](docs/genai.md)
for architecture, configuration, verification,
security considerations and deployment details.

## 10. Research Deliverables

- [Research Notebook](notebooks/Tanhueco_Pillar5_Capstone.ipynb)
- [Business Presentation](presentations/Business%20Deck.pptx)
- [Technical Presentation](presentations/Technical%20Deck.pdf)
- [Evaluation Results](reports/evaluation/rep00_evaluation.csv)
- [Evaluation Verification](reports/evaluation/rep00_verification.csv)
- [Model Configuration](models/rep00_config.json)
- [Reusable Source Code](src/README.md)
- [Research Reports](reports/README.md)
- [Governance Evidence](reports/governance/README.md)
- [Final Research Report](reports/Tanhueco_Pillar5_Final_Report.pdf)
- [Deployment Guide](docs/deployment.md)
- [GenAI Integration Guide](docs/genai.md)
- [Deployment Demonstration](demo/rep00_deployment_demo.mp4)
- [GenAI Demonstration](demo/rep00_genai_demo.mp4)

## 11. Intended Use and Limitations

This project is a historical research prototype
with a locally deployed recommendation application.

It is intended to support research, education and
technical feasibility assessment of historical
purchase-based recommendation systems.

The findings do not establish:

- Causal commercial uplift.
- Production service reliability.
- Demographic fairness.
- Formal standards conformity.
- Readiness for unrestricted operational deployment.

Further validation and risk treatment would be
required before production adoption.

## 12. Author

Timothy Tanhueco

Postgraduate Diploma in Artificial Intelligence
and Machine Learning

Asian Institute of Management

## 13. Dataset Citation

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.

https://doi.org/10.24432/C5BW33
