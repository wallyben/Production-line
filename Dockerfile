FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

FROM base AS builder
RUN pip install hatchling
COPY pyproject.toml .
RUN pip install --no-cache-dir ".[dev]" --target /install

FROM base AS production
COPY --from=builder /install /usr/local/lib/python3.12/site-packages
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini .
COPY config/ ./config/
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
