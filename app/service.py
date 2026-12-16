# ============================================================
# REP-00 Recommendation Service
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from app.settings import PROJECT_ROOT, load_settings
from src.model_artifact import (
    calculate_sha256,
    load_artifact,
)
from src.recommendation import recommend

# ============================================================
# 1. Recommendation service
# ============================================================

class RecommendationService:
    """Serve recommendations from the locked REP-00 artifact."""

    def __init__(self, settings=None):

        self.settings = (
            settings if settings is not None
            else load_settings()
        )

        model_settings = self.settings["model"]

        artifact_path = (
                PROJECT_ROOT / model_settings["artifact_path"]
        )

        # Verify artifact integrity before loading.
        self.artifact_sha256 = calculate_sha256(
            artifact_path
        )

        if (
                self.artifact_sha256
                != model_settings["expected_sha256"]
        ):
            raise ValueError("Artifact SHA-256 mismatch.")

        # Restore the existing model.
        self.artifact = load_artifact(artifact_path)

        if (
                self.artifact["candidate_id"]
                != model_settings["candidate_id"]
        ):
            raise ValueError("Artifact candidate mismatch.")

        self.customer_rankings = (
            self.artifact["customer_rankings"]
        )

        self.popularity_ranking = (
            self.artifact["popularity_ranking"]
        )

    # ========================================================
    # 2. Model metadata
    # ========================================================

    def get_metadata(self):
        """Return non-customer-specific model information."""

        return {
            "candidate_id": self.artifact["candidate_id"],
            "model_name": self.artifact["model_name"],
            "known_customers": len(self.customer_rankings),
            "catalog_size": len(self.popularity_ranking),
            "artifact_sha256": self.artifact_sha256,
        }

    # ========================================================
    # 3. Recommendation generation
    # ========================================================

    def get_recommendations(
            self,
            customer_id,
            k=None,
            task=None,
            use_fallback=None,
    ):
        """Generate recommendations with source attribution."""

        defaults = self.settings["recommendation"]

        if k is None:
            k = defaults["default_k"]

        if task is None:
            task = defaults["default_task"]

        if use_fallback is None:
            use_fallback = defaults["default_fallback"]

        customer_id = float(customer_id)

        if k not in defaults["allowed_k"]:
            raise ValueError("Unsupported recommendation size.")

        native = recommend(
            customer_id=customer_id,
            customer_rankings=self.customer_rankings,
            popularity_ranking=self.popularity_ranking,
            k=k,
            task=task,
            use_fallback=False,
        )

        if use_fallback:
            products = recommend(
                customer_id=customer_id,
                customer_rankings=self.customer_rankings,
                popularity_ranking=self.popularity_ranking,
                k=k,
                task=task,
                use_fallback=True,
            )
        else:
            products = native

        recommendations = [
            {
                "rank": rank,
                "stock_code": product,
                "source": (
                    "native" if rank <= len(native)
                    else "fallback"
                ),
            }
            for rank, product in enumerate(products, start=1)
        ]

        return {
            "candidate_id": self.artifact["candidate_id"],
            "known_customer": (
                    customer_id in self.customer_rankings
            ),
            "task": task,
            "requested_k": k,
            "returned_count": len(products),
            "native_count": len(native),
            "fallback_count": len(products) - len(native),
            "fallback_enabled": use_fallback,
            "complete": len(products) == k,
            "recommendations": recommendations,
        }