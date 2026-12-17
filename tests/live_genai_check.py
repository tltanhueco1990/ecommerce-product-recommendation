# ============================================================
# REP-00 Live Generative AI Verification
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import json
from copy import deepcopy

from app.explanation_service import ExplanationService


def main():
    """Verify live inference using synthetic recommendation evidence."""

    service = ExplanationService(enabled=True)

    scenarios = {
        "Native Buy Again": {
            "candidate_id": "REP-00",
            "task": "primary",
            "requested_k": 10,
            "returned_count": 10,
            "native_count": 10,
            "fallback_count": 0,
            "fallback_enabled": False,
            "complete": True,
        },
        "Empty Discovery": {
            "candidate_id": "REP-00",
            "task": "discovery",
            "requested_k": 10,
            "returned_count": 0,
            "native_count": 0,
            "fallback_count": 0,
            "fallback_enabled": False,
            "complete": False,
        },
        "Discovery with Popularity Fallback": {
            "candidate_id": "REP-00",
            "task": "discovery",
            "requested_k": 10,
            "returned_count": 10,
            "native_count": 0,
            "fallback_count": 10,
            "fallback_enabled": True,
            "complete": True,
        },
    }

    total_neurons = 0.0
    successful = 0

    for name, evidence in scenarios.items():
        print("\n" + "=" * 60)
        print("Scenario:", name)
        print("=" * 60, flush=True)

        original = deepcopy(evidence)

        explanation = service.explain(evidence)

        print(json.dumps(explanation, indent=2))

        unchanged = evidence == original

        print("Original evidence unchanged:", unchanged)

        total_neurons += explanation["neurons"] or 0

        if explanation["status"] == "success" and unchanged:
            successful += 1

    print("\n" + "=" * 60)
    print("LIVE VERIFICATION SUMMARY")
    print("=" * 60)
    print(f"Successful scenarios: {successful}/{len(scenarios)}")
    print(f"Total neurons consumed: {total_neurons:.4f}")

    return successful == len(scenarios)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)