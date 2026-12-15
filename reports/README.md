
# Research Reports and Evidence

## Final Research Report

[Tanhueco Pillar 5 Final Report](Tanhueco_Pillar5_Final_Report.pdf)

The final report consolidates the research methodology,
experimental findings, responsible AI assessment,
business implications and reproducibility evidence.

## 1. Evaluation Evidence

The evaluation directory contains results generated
by the standalone REP-00 evaluation module.

- [Evaluation Results](evaluation/rep00_evaluation.csv)
- [Verification Results](evaluation/rep00_verification.csv)

The evaluation results contain 18 aggregate records
covering chronological validation and independent
test evaluation.

The verification file contains 15 successful
automated evaluation checks.

## 2. Principal Evaluation Findings

| Metric | Result |
|---|---:|
| Validation native primary NDCG@10 | 0.289832372544 |
| Test native primary NDCG@10 | 0.317717177694 |
| Absolute NDCG difference | 0.027884805150 |
| Native primary Top-10 completeness | 91.99% |
| Fallback primary Top-10 completeness | 100% |
| Native discovery Top-10 completeness | 0% |
| Fallback discovery Top-10 completeness | 100% |

Coverage results refer to the respective eligible
independent test populations.

## 3. Governance Evidence

The governance directory is reserved for supporting
risk, fairness, reliability and standards-based
assessment evidence.

The complete governance methodology and findings
are documented in the original research notebook.

## 4. Evidence Reconstruction

From the repository root:

```bash
python -m src.evaluation
```

The evaluation module regenerates the standalone
evaluation evidence following successful verification.

## 5. Interpretation and Limitations

The evidence supports offline research reproducibility.

It does not establish:

- Causal commercial effectiveness
- Production readiness
- Demographic fairness
- Formal standards conformity

Refer to the complete research notebook for detailed
methodology, experimental results and limitations.

[Research Notebook](../notebooks/Tanhueco_Pillar5_Capstone.ipynb)
