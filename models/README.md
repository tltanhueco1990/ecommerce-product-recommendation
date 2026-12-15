
# Model Configuration and Artifacts

## 1. Selected Candidate

- Candidate ID: REP-00
- Model: Personalized Repeat-Purchase
- Selection metric: Native primary NDCG@10
- Primary recommendation cutoff: K=10

## 2. Files

| File | Purpose |
|---|---|
| rep00_config.json | Locked model configuration |
| rep00_artifact.json | Generated inference artifact |
| .gitkeep | Directory preservation |

The configuration is intended for version control.

The generated artifact is retained locally and
excluded from Git because it contains customer-level
purchase associations.

## 3. Artifact Reconstruction

From the repository root, execute:

```bash
python -m src.model_artifact
```

## 4. Verified Artifact Characteristics

| Characteristic | Result |
|---|---:|
| Historical customers | 4,082 |
| Historical interactions | 232,018 |
| Historical catalog products | 3,623 |
| Observed artifact size | 1,955,893 bytes |
| Artifact verification | 8/8 passed |

The JSON artifact preserves customer rankings and
the global popularity ranking required for inference.

Complete ranking equality was verified following
serialization and restoration.

The standalone artifact is not a complete copy of
the original notebook research artifact.

## 5. Integrity and Limitations

The reconstruction module calculates a SHA-256
fingerprint for the generated artifact.

The fingerprint identifies the generated file but
does not independently establish authenticity.

The artifact represents historical purchase patterns
and is not authorized for production deployment.
