# REP-00 Deployment Guide

AIM PGDAIML | Pillar 5 Capstone
Step 8: Deployment and MLOps

## 1. Purpose

This document describes the local deployment,
operational verification, version management,
recovery, and rollback procedures for the
REP-00 recommendation system.

The application is a historical research
prototype, not a production-authorized system.

## 2. Deployment Architecture

The application consists of:

- FastAPI application and REST endpoints
- HTML, CSS, and JavaScript interface
- Serialized REP-00 recommendation artifact
- YAML-driven deployment configuration
- In-memory operational monitoring
- MLflow historical experiment tracking
- Docker containerization
- GitHub Actions continuous integration

The deployment preserves the selected model
configuration and recommendation ranking logic.

## 3. Verified Deployment Baseline

| Component | Version or identifier |
|---|---|
| Application | 1.0.0 |
| Selected model | REP-00 |
| Artifact schema | 1 |
| Docker image | rep00:1.0.0 |
| Git commit | c1cb10b |
| Local Python | 3.13.14 |
| Container Python | 3.13.18 |
| Docker Engine | 29.10.2 |
| MLflow | 3.18.1 |
| Historical customers | 4,082 |
| Historical product catalog | 3,623 |

### 3.1 Artifact Integrity

The verified SHA-256 fingerprint is:

```text
532c8c20faf3c35f5a1e209b63a8eda516e673ee69ce6e0f0873cffaea99e5e5
```

The serialized artifact is maintained locally
and excluded from the public Git repository.

The Docker container accesses the artifact
through a read-only bind mount.

### 3.2 Verification Evidence

| Verification activity | Result |
|---|---|
| Local automated tests | 45 passed |
| Ruff application and test checks | Passed |
| Artifact-independent tests | 10 passed locally |
| GitHub Actions CI | Passed |
| Docker image construction | Successful |
| Container startup | Successful |
| Container non-root execution | Verified |
| Container artifact fingerprint | Matched |
| Read-only artifact mount | Verified |
| Historical MLflow records | 18 registered |

GitHub Actions workflow:

https://github.com/tltanhueco1990/ecommerce-product-recommendation/actions/runs/49762837665

The MLflow records represent retrospective
imports of historical evaluation results,
not newly executed model training runs.

Local automated testing reported one
dependency deprecation warning.

Remote CI verifies artifact-independent
behavior and does not replace historical
artifact-dependent integration testing.

## 4. Version Management

The original verified deployment baseline is
version 1.0.0.

The current application version is 1.1.0,
which introduces optional GenAI explanations
without changing the selected recommendation
model or artifact schema.

The identifiers in Sections 4.1 and 4.2
refer specifically to the version 1.0.0
deployment baseline.

### 4.1 Source Code Identifier

```text
c1cb10b0e5a4865577e296825a6eb4cafaf71a57
```

### 4.2 Docker Image Identifier

```text
sha256:bc3758b1e4fc5a7d936db304a74ad94ed255390f9c33ccf56697ae6a6ce17bc3
```

### 4.3 Versioning Policy

Application versions follow a MAJOR.MINOR.PATCH
versioning convention.

- MAJOR: incompatible application changes.
- MINOR: backward-compatible functionality.
- PATCH: backward-compatible corrections.

Application versions are maintained separately
from model candidate identifiers and artifact
schema versions.

Future releases must preserve traceability
between source code, deployment configuration,
container image, and model artifact.

Existing verified image tags must not be
overwritten by subsequent releases.

## 5. Local Deployment

### 5.1 Prerequisites

- Python 3.13
- Git
- Docker Desktop for container deployment
- Historical REP-00 model artifact
- Available local application port 8000

Execute commands from the repository root.

### 5.2 Python Environment

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Install deployment dependencies:

```bash
python -m pip install -r requirements-deployment.txt
python -m pip check
```

### 5.3 Artifact Preparation

If the historical artifact is unavailable,
obtain the original UCI Online Retail dataset
and place it at:

```text
data/raw/online retail.xlsx
```

Generate the artifact:

```bash
python -m src.model_artifact
```

Verify its SHA-256 fingerprint:

```bash
sha256sum models/rep00_artifact.json
```

The fingerprint must match the expected value
in configs/deployment.yaml.

Investigate any mismatch before deployment.
Do not bypass the artifact integrity check.

### 5.4 Native Application Execution

```bash
python -m app.main
```

Open the application:

http://127.0.0.1:8000

Stop native execution before starting the
Docker deployment on the same host port.

### 5.5 Docker Image Construction

Build the current application release:

```bash
docker build -t rep00:1.1.0 .
```

Do not overwrite the existing version 1.0.0
or rollback-baseline image tags.

### 5.6 Docker Container Execution

For Windows Git Bash, without hosted inference:

```bash
MSYS_NO_PATHCONV=1 docker run -d \
  --name rep00-app-v110 \
  -p 127.0.0.1:8000:8000 \
  --mount "type=bind,source=$(pwd -W)/models/rep00_artifact.json,target=/app/models/rep00_artifact.json,readonly" \
  rep00:1.1.0
```

The model artifact is mounted read-only
rather than embedded in the Docker image.

The container executes using a non-root user.

Hosted inference additionally requires
Cloudflare credentials supplied at runtime.

Refer to the [GenAI Integration Guide](genai.md)
for credential configuration and execution.

Stop any existing application container using
host port 8000 before starting another instance.

### 5.7 Application Endpoints

| Endpoint | Purpose |
|---|---|
| / | Application dashboard |
| /docs | Interactive API documentation |
| /api/health | Application health |
| /api/model | Model metadata |
| /api/recommend | Recommendation generation |
| /api/metrics | Operational monitoring |

## 6. Operational Recovery

An existing stopped container can be restarted:

```bash
docker start rep00-app-v110
```

Inspect application logs:

```bash
docker logs rep00-app-v110
```

Stop the container gracefully:

```bash
docker stop rep00-app-v110
```

Restarting an existing container constitutes
operational recovery, not version rollback.

In-memory monitoring counters reset when the
application process restarts.

## 7. Version Rollback

### 7.1 Verified Recovery Image

The verified application image is preserved
under two local Docker tags:

- rep00:1.0.0
- rep00:rollback-baseline

Both tags reference the same verified image.

The recovery tag provides a convenient
reference for restoring the baseline release.

The recorded image ID remains the authoritative
identifier because Docker tags are mutable.

### 7.2 Rollback Triggers

Consider rollback when a subsequent release
introduces:

- Application startup failures
- Artifact integrity failures
- Recommendation ranking regressions
- API compatibility failures
- Unacceptable operational errors
- Material performance degradation

### 7.3 Rollback Procedure

Stop the affected application container:

```bash
docker stop rep00-app-v110
```

Remove the stopped application container:

```bash
docker rm rep00-app-v110
```

Verify the recovery image identifier:

```bash
docker image inspect rep00:rollback-baseline --format '{{.Id}}'
```

Verify the historical artifact fingerprint:

```bash
sha256sum models/rep00_artifact.json
```

Confirm both identifiers match the verified
deployment baseline before continuing.

Restore the baseline application:

```bash
MSYS_NO_PATHCONV=1 docker run -d \
  --name rep00-app \
  -p 127.0.0.1:8000:8000 \
  --mount "type=bind,source=$(pwd -W)/models/rep00_artifact.json,target=/app/models/rep00_artifact.json,readonly" \
  rep00:rollback-baseline
```

### 7.4 Post-Rollback Verification

Verify the following:

- Application startup completes successfully.
- Health endpoint responds successfully.
- Model metadata matches the baseline.
- Customer 12347 receives the original ranking.
- Discovery behavior remains unchanged.
- Popularity fallback remains functional.
- Operational monitoring records new requests.

### 7.5 Recovery Limitations

The recovery image is stored locally.

The recovery tag does not constitute an
independent backup or disaster recovery system.

The original compatible model artifact must
remain available.

In-memory monitoring counters are not preserved
across application restarts.

Recovery image identity has been verified.
Rollback between distinct application releases
has not been experimentally demonstrated.

## 8. Operational Monitoring

Operational metrics are available at:

http://127.0.0.1:8000/api/metrics

The application monitors:

- Application uptime
- Request volume
- Successful and unsuccessful requests
- Error rate
- Mean request latency
- 95th percentile request latency
- Recommendation request volume
- Recommendation completeness
- Fallback utilization

Monitoring statistics are maintained in memory.

Recommendation completeness measures whether
the requested number of products was returned.

Completeness does not establish recommendation
relevance, accuracy, fairness, or commercial
effectiveness.

## 9. Continuous Integration

GitHub Actions automatically verifies code
quality and artifact-independent tests.

The workflow is defined in:

.github/workflows/ci.yaml

The historical model artifact and raw dataset
are intentionally excluded from the repository.

Artifact-dependent integration tests are
executed locally.

Continuous deployment is not implemented.

## 10. Deployment Scope and Limitations

The application demonstrates local deployment
and foundational MLOps capabilities.

It does not establish:

- Production readiness
- Cloud deployment
- Production-scale performance
- Commercial recommendation effectiveness
- Regulatory or standards conformity
- Enterprise disaster recovery capability

Generative AI functionality remains disabled
in the verified version 1.0.0 baseline.

Version 1.1.0 introduces optional hosted GenAI
inference through Cloudflare Workers AI.

The recommendation application remains locally
deployed. Hosted inference does not constitute
cloud deployment of the complete application.

See the [GenAI Integration Guide](genai.md)
for implementation, verification, security
considerations and limitations.