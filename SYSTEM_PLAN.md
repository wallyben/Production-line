# Production System Plan

---

## 1. Final Production Architecture

**System:** Automated Revenue Pipeline
**Pattern:** Event-driven microservices, async job queues, scheduled ingestion
**Runtime:** Python 3.12 | FastAPI | Celery | Redis | PostgreSQL | Docker

```
[Data Sources] → [Ingestion Service] → [Processing Engine] → [Revenue Engine]
                        ↓                       ↓                    ↓
                  [Raw Store]           [Transform Layer]      [Output Targets]
                        ↓                       ↓                    ↓
                  [PostgreSQL]            [Redis Cache]        [Webhook / API]
                                               ↓
                                        [Monitoring / Alerting]
```

**Key decisions:**
- Async-first: all I/O non-blocking
- Queue-backed jobs: Celery + Redis broker
- DB: PostgreSQL via SQLAlchemy 2.x (async)
- API: FastAPI, versioned at `/api/v1`
- Secrets: env-only, never committed
- Deployment: Docker Compose (dev) → Kubernetes (prod)

---

## 2. Execution Work Breakdown Structure

### Phase 1 — Foundation
- [ ] P1.1 Repo scaffold + venv
- [ ] P1.2 Docker Compose: postgres, redis, app
- [ ] P1.3 DB schema + Alembic migrations
- [ ] P1.4 Settings module (pydantic-settings)
- [ ] P1.5 Logging config (structured JSON)

**Depends on:** nothing
**Gate:** `docker compose up` starts clean; migrations apply

### Phase 2 — Ingestion
- [ ] P2.1 Ingestion service skeleton
- [ ] P2.2 Source adapter interface (abstract base)
- [ ] P2.3 First source adapter (HTTP polling)
- [ ] P2.4 Raw record storage (DB write)
- [ ] P2.5 Celery beat schedule for polling

**Depends on:** P1 complete
**Gate:** Records appear in `raw_records` table on schedule

### Phase 3 — Processing
- [ ] P3.1 Processing worker skeleton
- [ ] P3.2 Transform pipeline (chain pattern)
- [ ] P3.3 Deduplication logic
- [ ] P3.4 Validation layer (pydantic models)
- [ ] P3.5 Write to `processed_records`

**Depends on:** P2 complete
**Gate:** Processed records pass validation; duplicates rejected

### Phase 4 — Revenue Engine
- [ ] P4.1 Revenue calculation module
- [ ] P4.2 Rule engine (config-driven)
- [ ] P4.3 Output target adapters (webhook, email, db)
- [ ] P4.4 Ledger writes (immutable append)
- [ ] P4.5 Revenue API endpoints

**Depends on:** P3 complete
**Gate:** Revenue events written to ledger; endpoints return correct totals

### Phase 5 — Observability
- [ ] P5.1 Prometheus metrics endpoint
- [ ] P5.2 Grafana dashboard JSON
- [ ] P5.3 Alerting rules (queue depth, error rate)
- [ ] P5.4 Health check endpoints
- [ ] P5.5 Sentry integration

**Depends on:** P4 complete
**Gate:** Metrics scraping works; health endpoint returns 200

### Phase 6 — Hardening
- [ ] P6.1 Rate limiting (slowapi)
- [ ] P6.2 Auth (API key middleware)
- [ ] P6.3 Input sanitisation on all endpoints
- [ ] P6.4 Secret rotation procedure documented
- [ ] P6.5 Load test (locust, 500 RPS target)

**Depends on:** P5 complete
**Gate:** Load test passes; auth rejects invalid keys

---

## 3. Phase Gates

| Phase | Validation | Stop Condition |
|-------|-----------|----------------|
| P1 | `docker compose up` clean; `alembic upgrade head` succeeds | DB connection fails after 3 retries |
| P2 | Records in `raw_records` within 1 poll cycle | No data after 2× schedule interval |
| P3 | 0 invalid records in `processed_records`; dedup rate < 5% anomaly | Validation error rate > 1% |
| P4 | Revenue ledger append-only verified; API returns correct totals | Ledger write fails or totals mismatch |
| P5 | Prometheus scrape succeeds; health returns 200 | Metrics missing; alert rules broken |
| P6 | Auth blocks 100% invalid keys; load test < 200ms p99 | p99 > 500ms or auth bypass found |

**Universal stop conditions:**
- Any secret committed to git → halt, rotate, purge history
- Data loss detected at any layer → halt, root-cause before proceeding
- CI red > 24h → escalate, do not merge

---

## 4. Repo Scaffold

```
Production-line/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── health.py
│   │       └── revenue.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── logging.py
│   │   └── security.py
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── adapters/
│   │   │   ├── __init__.py
│   │   │   └── http_adapter.py
│   │   ├── service.py
│   │   └── scheduler.py
│   ├── processing/
│   │   ├── __init__.py
│   │   ├── pipeline.py
│   │   ├── transforms.py
│   │   ├── dedup.py
│   │   └── validators.py
│   ├── revenue/
│   │   ├── __init__.py
│   │   ├── calculator.py
│   │   ├── rules.py
│   │   ├── ledger.py
│   │   └── outputs/
│   │       ├── __init__.py
│   │       ├── webhook.py
│   │       └── email.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── raw_record.py
│   │   ├── processed_record.py
│   │   └── ledger_entry.py
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── celery_app.py
│   │   ├── ingest_tasks.py
│   │   └── process_tasks.py
│   └── main.py
├── config/
│   ├── rules.yaml
│   └── sources.yaml
├── deploy/
│   ├── k8s/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── configmap.yaml
│   │   └── secrets.yaml.template
│   └── grafana/
│       └── dashboard.json
├── tests/
│   ├── unit/
│   │   ├── test_pipeline.py
│   │   ├── test_calculator.py
│   │   ├── test_dedup.py
│   │   └── test_validators.py
│   ├── integration/
│   │   ├── test_ingestion.py
│   │   ├── test_revenue_api.py
│   │   └── conftest.py
│   └── load/
│       └── locustfile.py
├── .env.example
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── docker-compose.prod.yml
├── Dockerfile
├── Makefile
├── pyproject.toml
└── SYSTEM_PLAN.md
```

---

## 5. Core Modules

| Module | Location | Responsibility |
|--------|----------|---------------|
| `config` | `app/core/config.py` | Pydantic-settings; all env vars |
| `database` | `app/core/database.py` | Async SQLAlchemy engine + session |
| `security` | `app/core/security.py` | API key validation middleware |
| `celery_app` | `app/tasks/celery_app.py` | Celery instance + beat schedule |
| `http_adapter` | `app/ingestion/adapters/http_adapter.py` | Base + HTTP source polling |
| `pipeline` | `app/processing/pipeline.py` | Transform chain orchestrator |
| `dedup` | `app/processing/dedup.py` | Redis-backed deduplication |
| `validators` | `app/processing/validators.py` | Pydantic record validation |
| `calculator` | `app/revenue/calculator.py` | Revenue rule application |
| `rules` | `app/revenue/rules.py` | YAML rule loader + evaluator |
| `ledger` | `app/revenue/ledger.py` | Append-only ledger writes |
| `raw_record` | `app/models/raw_record.py` | SQLAlchemy ORM model |
| `processed_record` | `app/models/processed_record.py` | SQLAlchemy ORM model |
| `ledger_entry` | `app/models/ledger_entry.py` | Immutable ledger ORM model |

**Critical note — ledger:** `ledger_entry` rows are INSERT-only. No UPDATE/DELETE permitted at ORM or DB level. Enforce via DB trigger + ORM event listener.

---

## 6. CI/Test Plan

### Unit Tests
- [ ] All transform functions: input/output assertions
- [ ] Dedup: hit/miss/expiry cases
- [ ] Validator: valid, invalid, edge-case payloads
- [ ] Calculator: rule application, edge amounts, zero/negative
- [ ] Ledger: immutability enforced (assert UPDATE raises)

### Integration Tests
- [ ] Ingestion → raw_record write (test DB)
- [ ] Full pipeline: raw → processed (test DB + test Redis)
- [ ] Revenue API: POST triggers ledger write; GET returns correct totals
- [ ] Auth middleware: valid key passes, invalid rejects 401
- [ ] Health endpoint returns 200 with DB + Redis status

### Load Tests (locust)
- [ ] 500 RPS sustained for 60s
- [ ] p95 < 150ms, p99 < 200ms
- [ ] 0% error rate at target RPS
- [ ] Queue depth stays bounded (< 1000 pending)

### CI Pipeline (GitHub Actions)
```
on: [push, pull_request] → main, claude/*

jobs:
  lint:     ruff check + ruff format --check
  typecheck: mypy app/
  test:     pytest tests/unit tests/integration --cov=app --cov-fail-under=80
  security: bandit -r app/ + pip-audit
  build:    docker build --target production
```

**Merge requirements:** lint + typecheck + test + security all green. Coverage ≥ 80%.

---

## 7. Deployment Steps

### Dev
1. `cp .env.example .env` → fill values
2. `docker compose up -d postgres redis`
3. `alembic upgrade head`
4. `docker compose up -d app worker beat`
5. Verify: `curl localhost:8000/api/v1/health`

### Staging
1. Build image: `docker build -t revenue-system:$SHA --target production .`
2. Push to registry: `docker push registry/revenue-system:$SHA`
3. Run migrations: `docker run --env-file .env.staging revenue-system:$SHA alembic upgrade head`
4. Deploy app: `kubectl apply -f deploy/k8s/ --namespace staging`
5. Smoke test: health endpoint + 1 synthetic revenue event
6. Gate: all assertions pass before prod

### Production
1. Tag image: `docker tag revenue-system:$SHA revenue-system:latest`
2. Push: `docker push registry/revenue-system:latest`
3. Apply k8s: `kubectl apply -f deploy/k8s/ --namespace production`
4. Rolling update: `kubectl rollout status deployment/revenue-system`
5. Verify: health endpoint, Prometheus scrape, Grafana dashboard live
6. Monitor: 15 min observation window before marking deploy complete
7. Rollback trigger: error rate > 0.5% OR p99 > 500ms → `kubectl rollout undo`

### Secret Management
- All secrets in k8s Secrets (base64, not plaintext)
- Never in ConfigMap, env files in repo, or logs
- Rotate schedule: 90 days (API keys), 30 days (DB passwords)
