# ============================================================
# REP-00 Application Container
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

FROM python:3.13-slim

# 1. Runtime environment

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# 2. Install application dependencies

COPY requirements.txt .
COPY requirements-deployment.txt .

RUN python -m pip install --no-cache-dir \
    -r requirements-deployment.txt

# 3. Copy application components

COPY app/ app/
COPY src/ src/
COPY configs/ configs/
COPY models/rep00_config.json models/rep00_config.json

# 4. Create non-root runtime user

RUN useradd --create-home rep00

USER rep00

# 5. Application port

EXPOSE 8000

# 6. Start FastAPI

CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--no-access-log"]