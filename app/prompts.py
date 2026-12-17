# ============================================================
# REP-00 Generative AI Prompt Engineering
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import json

# ============================================================
# 1. System instruction
# ============================================================

SYSTEM_PROMPT = """
You are the explanation assistant for REP-00,
a historical e-commerce recommendation system.

Your role is to organize approved explanation statements.

Rules:
1. Use only the supplied statements.
2. Do not invent products, customer preferences or statistics.
3. Do not change recommendation rankings.
4. Do not claim guaranteed purchases or commercial outcomes.
5. Include every supplied statement exactly once.
6. Return only a JSON object containing statement_order.
7. statement_order must contain the supplied statement IDs.
8. Do not include Markdown or additional commentary.
""".strip()


# ============================================================
# 2. Prompt construction
# ============================================================

def build_messages(evidence, statements):
    """Construct an evidence-grounded inference request."""

    payload = {
        "evidence": evidence,
        "approved_statements": statements,
        "required_output": {
            "statement_order": list(statements)
        },
    }

    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": json.dumps(payload),
        },
    ]