# REP-00 Generative AI Integration

## 1. Purpose

The generative AI component enhances the existing REP-00
recommendation application through natural-language
explanations grounded in available recommendation evidence.

REP-00 remains the authoritative recommendation engine.
The generative AI component must not modify product
selection, recommendation rankings or fallback logic.

## 2. Provider and Model Selection

- Provider: Cloudflare Workers AI
- Model: GPT-OSS 20B
- Model ID: @cf/openai/gpt-oss-20b
- Integration: REST API
- HTTP client: HTTPX 0.29.0
- Deployment: Local application with hosted inference
- Authentication: Environment-based API credentials

The model was selected based on implementation feasibility,
available capabilities and preliminary cost considerations.

Comparative model superiority has not been established.

## 3. Connectivity Verification

Date: 2026-12-17

A live inference request was executed using synthetic text.

| Metric | Observed Result |
|---|---|
| HTTP status | 200 |
| API success | True |
| Prompt tokens | 74 |
| Completion tokens | 58 |
| Total tokens | 132 |
| Neurons consumed | Approximately 2.9273 |
| Generated response | Hello, REP-00! |

The smoke test confirmed provider connectivity,
authentication, inference authorization, model execution,
response parsing feasibility and usage telemetry availability.

No customer information or recommendation artifacts
were transmitted during this test.

Inference latency was not measured.

The smoke test does not establish explanation accuracy,
production reliability or comparative model performance.

Final verification: 7/7 tests passed in 0.06 seconds.
Ruff reported no remaining lint findings.

## 4. Evidence Preparation and Deterministic Explanations

The explanation module uses an explicit allowlist of
eight recommendation evidence fields:

- Candidate ID
- Recommendation task
- Requested recommendation count
- Returned recommendation count
- Native recommendation count
- Fallback recommendation count
- Fallback enabled status
- Recommendation completeness

Customer identifiers, individual product identifiers,
purchase histories and credentials are excluded from
the explanation payload.

The existing recommendation engine and model artifact
remain unchanged.

Deterministic explanations provide a mechanism for
graceful degradation when external inference is
disabled, unavailable or rejected.

### Verification

Seven synthetic unit tests were implemented to assess
evidence minimization, result preservation, native
recommendations, empty discovery results, popularity
fallback, mixed-source results and purchase guarantee
disclaimers.

Initial execution: 7/7 tests passed in 0.15 seconds.

An ISC004 lint finding was identified involving
intentional implicit string concatenation within
a list. Explicit parentheses were introduced to
remove the ambiguity without altering intended behavior.

These tests do not establish comprehensive explanation
accuracy, privacy compliance or production reliability.

## 5. Prompt Engineering

The explanation component uses structured prompts containing
system instructions, approved recommendation evidence,
approved explanatory statements and a JSON output contract.

The model is instructed to return an ordered collection
of approved statement identifiers rather than unrestricted
factual assertions.

This constrained-generation approach reduces opportunities
for unsupported factual claims while limiting linguistic
flexibility.

Prompt instructions alone do not guarantee model compliance.
Application-level output validation is required.

### Verification

Five synthetic unit tests were implemented to verify:

- Message structure
- System instruction inclusion
- Evidence serialization
- Approved statement serialization
- Prompt restrictions

All five tests passed.

An I001 import-formatting finding was resolved using
Ruff's automated import correction.

Final lint verification passed.

No external inference requests were required for these tests.

## 6. Inference Implementation

The generative AI explanation component consists of:

- app/genai.py: Evidence extraction, approved statements,
  output validation and deterministic rendering.
- app/prompts.py: Structured prompt construction.
- app/cloudflare_client.py: Hosted inference and telemetry.
- app/explanation_service.py: Explanation orchestration
  and graceful degradation.

The provider client uses environment-based credentials,
a configured request timeout of 30 seconds, a maximum
token setting of 512 and low reasoning effort.

The application validates generated statement identifiers
before rendering locally approved explanatory content.

Invalid or unavailable inference results are replaced
with deterministic explanations.

### 6.1 Unit Verification

All 23 GenAI unit tests passed in 0.41 seconds.

Ruff reported no remaining lint findings for the
inspected implementation and test files.

### 6.2 Live Inference Verification

Date: 2026-12-17

Three synthetic recommendation scenarios were evaluated
using Cloudflare Workers AI and GPT-OSS 20B.

| Scenario | Status | Latency (ms) | Tokens | Neurons |
|---|---|---:|---:|---:|
| Native Buy Again | Success | 2178.759 | 336 | 6.4091 |
| Empty Discovery | Success | 2027.738 | 392 | 7.5091 |
| Discovery with Fallback | Success | 1616.007 | 356 | 6.8000 |

Summary:

- Successful scenarios: 3/3
- Original evidence preserved: 3/3
- Total input tokens: 973
- Total completion tokens: 111
- Total tokens: 1084
- Total neurons: 20.7182
- Mean observed latency: 1940.835 ms

No customer identifiers, individual product identifiers
or purchase histories were transmitted.

The results demonstrate initial hosted inference
integration feasibility and successful output validation.

All three generated explanations retained the original
approved statement order. Consequently, an improvement
over deterministic explanation quality has not been
established.

The limited sample does not establish production
reliability, scalability or comparative model quality.

## 7. Application Integration

The REP-00 application was upgraded to version 1.1.0
with optional generative AI explanations.

Hosted inference requires both deployment-level
enablement and explicit request-level activation.

The dashboard displays validated explanations,
inference status, latency, token consumption
and neuron consumption.

The recommendation engine and model artifact
remain unchanged.

### 7.1 Frontend Verification

Three hosted inference scenarios were successfully
demonstrated:

| Scenario | Returned | Native | Fallback | Status |
|---|---:|---:|---:|---|
| Buy Again | 10 | 10 | 0 | Success |
| Empty Discovery | 0 | 0 | 0 | Success |
| Discovery with Fallback | 10 | 0 | 10 | Success |

Empty recommendation results retain their explanation,
resolving corrective action CA-04.

### 7.2 Operational Monitoring

The existing /api/metrics endpoint was extended
with aggregate GenAI operational telemetry.

Observed verification results:

- Recommendation requests: 2
- Successful HTTP requests: 2
- HTTP errors: 0
- Hosted explanations: 1
- Deterministic explanations: 1
- Hosted inference success rate: 100% (1/1)
- Inference latency: 2204.691 ms
- Input tokens: 320
- Completion tokens: 33
- Total tokens: 353
- Neurons consumed: 6.7182

Metrics are process-local and reset upon restart.
Reported resource consumption is not independently
reconciled against provider billing.

These observations establish initial integration
feasibility rather than production reliability.

## 8. Testing and Resilience Verification

The full local regression suite completed with
86 passing tests, zero failures and one existing
Starlette deprecation warning.

Ruff static analysis passed.

A missing-credentials scenario was demonstrated
with hosted inference requested but the Cloudflare
API token temporarily unavailable.

The application successfully returned all ten
native recommendations and substituted a local
deterministic explanation.

This demonstrates graceful degradation under
missing credentials without modifying REP-00
recommendation rankings.

The demonstration does not establish resilience
against every possible external provider failure.

## 9. Containerized Deployment

The GenAI-enhanced REP-00 application was
successfully deployed using Docker.

| Property | Value |
|---|---|
| Application version | 1.1.0 |
| Docker image | rep00:1.1.0 |
| Container | rep00-app-v110 |
| Image size | 405.98 MB |
| Previous image size | 403.52 MB |
| Relative size increase | 0.61% |
| Rollback baseline | rep00:rollback-baseline |

Cloudflare credentials are supplied through
runtime environment variables rather than
embedded in the Docker image.

The historical recommendation artifact is
mounted as a read-only external file.

### 9.1 Container Verification

- Successful HTTP requests: 6/6
- HTTP errors: 0
- Successful hosted explanations: 1/1
- Native recommendations returned: 10/10
- Inference latency: 1126.665 ms
- Input tokens: 303
- Completion tokens: 33
- Total tokens: 336
- Neurons consumed: 6.4091

Deterministic recovery under missing credentials
was also demonstrated inside the container.

These results demonstrate initial containerized
integration feasibility, not production-scale
performance or reliability.

### 9.2 Deployment Limitations

Runtime credentials remain accessible to users
with sufficient Docker inspection privileges.

Operational metrics are process-local.

The previous deployment image is retained for
rollback. A complete rollback recovery exercise
has not been performed.

## 10. Reproducing the GenAI Integration

### 10.1 Prerequisites

- Working REP-00 application and historical artifact.
- Cloudflare account with Workers AI access.
- API credentials authorized for inference.
- Deployment dependencies installed.

### 10.2 Runtime Credential Configuration

For Windows Git Bash:

```bash
read -rsp "Cloudflare Account ID: " CLOUDFLARE_ACCOUNT_ID; echo
export CLOUDFLARE_ACCOUNT_ID
```

```bash
read -rsp "Cloudflare API token: " CLOUDFLARE_API_TOKEN; echo
export CLOUDFLARE_API_TOKEN
```

Credentials must not be committed to Git,
embedded in source code or included in
demonstration recordings.

### 10.3 Native Application Execution

```bash
python -m app.main
```

Open http://127.0.0.1:8000 and enable the
GenAI explanation option before generating
recommendations.

Deployment-level GenAI enablement must also
be configured in configs/deployment.yaml.

### 10.4 Containerized Execution

```bash
docker build -t rep00:1.1.0 .
```

```bash
MSYS_NO_PATHCONV=1 docker run -d \
  --name rep00-app-v110 \
  -p 127.0.0.1:8000:8000 \
  --env CLOUDFLARE_ACCOUNT_ID \
  --env CLOUDFLARE_API_TOKEN \
  --mount "type=bind,source=$(pwd -W)/models/rep00_artifact.json,target=/app/models/rep00_artifact.json,readonly" \
  rep00:1.1.0
```

Stop any existing container occupying port 8000
before executing this command.

An existing container retains the environment
configuration supplied at creation. Recreate
the container when runtime credentials change.

### 10.5 Verification

```bash
python -m pytest tests/ -q
ruff check app tests
```

The local regression suite requires the
historical recommendation artifact.

Inspect the dashboard explanation status and
aggregate operational metrics at:

http://127.0.0.1:8000/api/metrics

### 10.6 Credential Cleanup

After completing the demonstration:

```bash
unset CLOUDFLARE_ACCOUNT_ID CLOUDFLARE_API_TOKEN
```

Unsetting shell variables does not remove
credentials from an existing Docker container.

Stop and remove the container when it is
no longer required.

## 11. Demonstration Video

The [GenAI demonstration video](../demo/rep00_genai_demo.mp4)
illustrates the containerized REP-00 application,
optional hosted explanations, deterministic
explanations and operational monitoring.

## 12. References

- https://developers.cloudflare.com/workers-ai/
- https://developers.cloudflare.com/workers-ai/models/gpt-oss-20b/
- https://developers.cloudflare.com/workers-ai/platform/pricing/