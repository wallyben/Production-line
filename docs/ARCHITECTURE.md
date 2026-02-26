# Production Architecture — Automated Revenue System

## 1. Final Production Architecture

### System Boundary
```
Internet → Nginx (TLS) → API Gateway → FastAPI App
                                      → Celery Workers (async tasks)
                                      → PostgreSQL (primary store)
                                      → Redis (queue + cache)
                                      → Stripe (payment processing)
                                      → SendGrid (email delivery)
```

### Component Map
- **api/** — FastAPI REST endpoints; stateless; horizontally scalable
- **core/** — Business logic; pure functions; no I/O
- **workers/** — Celery task definitions; billing cycles, email sends, webhooks
- **models/** — SQLAlchemy ORM models
- **services/** — External client wrappers (Stripe, SendGrid)
- **db/** — Alembic migrations, connection pooling

### Data Flows
1. Lead → `POST /subscriptions` → DB write → Stripe customer create (worker)
2. Stripe webhook → `POST /webhooks/stripe` → payment confirmed → fulfillment worker queued
3. Fulfillment worker → product delivery email → DB status update
4. Cron worker (daily) → billing retry → churn detection → metrics write
5. Metrics aggregator → `/api/dashboard` endpoint → JSON response

### Infrastructure
- **Runtime**: Docker containers on VPS/cloud VM
- **DB**: PostgreSQL 15, single primary + read replica
- **Cache/Queue**: Redis 7, two DBs (0=cache, 1=queue)
- **Reverse proxy**: Nginx with TLS termination
- **CI/CD**: GitHub Actions → Docker build → SSH deploy

### Scaling Triggers
- API pods: scale at >70% CPU for 5 min
- Workers: scale at queue depth >500 tasks
- DB: promote read replica when write latency >100ms

---

## 2. Execution Work Breakdown Structure

### Phase 0 — Foundation (no dependencies)
- [ ] P0.1 Initialize repo, pyproject.toml, .env.example
- [ ] P0.2 Docker Compose: app, db, redis, worker, nginx
- [ ] P0.3 Alembic init, first migration (users, subscriptions, payments)
- [ ] P0.4 CI pipeline: lint + test on PR

### Phase 1 — Core Models (depends: P0.3)
- [ ] P1.1 `User` model (id, email, created_at, status)
- [ ] P1.2 `Subscription` model (user_id, plan, stripe_id, status, period_end)
- [ ] P1.3 `Payment` model (subscription_id, amount, currency, stripe_pi, status)
- [ ] P1.4 `Product` model (slug, name, delivery_type, metadata jsonb)

### Phase 2 — API Layer (depends: P1.*)
- [ ] P2.1 Auth: JWT issue/verify, `/auth/token`, `/auth/refresh`
- [ ] P2.2 Subscriptions CRUD: `POST`, `GET`, `DELETE /subscriptions`
- [ ] P2.3 Webhook receiver: `POST /webhooks/stripe` (signature validation)
- [ ] P2.4 Dashboard: `GET /dashboard/metrics` (aggregated, cached 5 min)
- [ ] P2.5 Health: `GET /health` (db ping, redis ping, response <200ms)

### Phase 3 — Workers (depends: P1.*, P2.3)
- [ ] P3.1 `create_stripe_customer` — idempotent, retry x3
- [ ] P3.2 `charge_subscription` — billing cycle trigger
- [ ] P3.3 `deliver_product` — email + download link generation
- [ ] P3.4 `retry_failed_payment` — exponential backoff, 3 attempts
- [ ] P3.5 `detect_churn` — daily cron, flag at-risk users
- [ ] P3.6 `aggregate_metrics` — hourly cron, writes to metrics table

### Phase 4 — Services (depends: P0.1)
- [ ] P4.1 `StripeClient`: create_customer, create_payment_intent, cancel_subscription
- [ ] P4.2 `EmailClient`: send_transactional (SendGrid template IDs)
- [ ] P4.3 `StorageClient`: generate_signed_url (S3-compatible)

### Phase 5 — Hardening (depends: P2.*, P3.*)
- [ ] P5.1 Rate limiting (slowapi): 100 req/min per IP
- [ ] P5.2 Input validation audit (Pydantic v2 strict mode)
- [ ] P5.3 Secrets rotation procedure documented
- [ ] P5.4 Idempotency keys on all payment endpoints
- [ ] P5.5 Webhook replay protection (store processed event IDs, 24h TTL)

### Phase 6 — Observability (depends: P5.*)
- [ ] P6.1 Structured JSON logging (structlog)
- [ ] P6.2 Prometheus metrics endpoint `/metrics`
- [ ] P6.3 Sentry error tracking integration
- [ ] P6.4 Uptime alert: HTTP check every 60s

---

## 3. Phase Gates

### Gate 0 → 1: Foundation Ready
- `docker compose up` starts cleanly
- All migrations apply without error
- `pytest tests/unit` passes (0 failures)
- **STOP** if: DB won't connect, Redis unreachable

### Gate 1 → 2: Models Validated
- All FK constraints enforced
- Alembic downgrade/upgrade round-trips cleanly
- **STOP** if: migration conflict detected

### Gate 2 → 3: API Functional
- All endpoints return correct HTTP codes in integration tests
- Stripe webhook signature validation tested with CLI
- `/health` returns 200 in <200ms under load
- **STOP** if: auth bypass possible, webhook accepts unsigned payloads

### Gate 3 → 4: Workers Stable
- Each worker tested with mocked external clients
- No task leaks under 1000 simulated events
- Retry logic verified: failed tasks requeue, don't duplicate
- **STOP** if: duplicate charges possible, delivery not idempotent

### Gate 4 → 5: Services Integrated
- Stripe Sandbox: full subscription lifecycle (create → charge → cancel)
- SendGrid: transactional email delivered in test environment
- **STOP** if: live keys used in tests

### Gate 5 → 6: Hardened
- OWASP ZAP scan: 0 high-severity findings
- Load test: 500 concurrent users, p99 <800ms
- **STOP** if: any auth vulnerability found

### Gate 6 → Deploy: Observable
- Logs emitting structured JSON in staging
- Sentry receiving test errors
- **STOP** if: PII present in logs

---

## 4. Repo Scaffold

```
Production-line/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── app.py               # FastAPI app factory
│   │   ├── dependencies.py      # Auth, DB session injection
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── subscriptions.py
│   │   │   ├── webhooks.py
│   │   │   ├── dashboard.py
│   │   │   └── health.py
│   │   └── middleware.py        # Rate limiting, CORS, logging
│   ├── core/
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── security.py          # JWT, password hashing
│   │   └── exceptions.py        # Domain exceptions
│   ├── models/
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── subscription.py
│   │   ├── payment.py
│   │   └── product.py
│   ├── services/
│   │   ├── stripe_client.py
│   │   ├── email_client.py
│   │   └── storage_client.py
│   ├── workers/
│   │   ├── celery_app.py        # Celery config + beat schedule
│   │   ├── billing.py           # charge_subscription, retry_failed_payment
│   │   ├── fulfillment.py       # deliver_product
│   │   ├── crm.py               # create_stripe_customer, detect_churn
│   │   └── metrics.py           # aggregate_metrics
│   └── db/
│       ├── session.py           # Engine, session factory
│       └── migrations/          # Alembic env + versions
├── tests/
│   ├── unit/
│   │   ├── test_core_security.py
│   │   ├── test_workers_billing.py
│   │   └── test_services_stripe.py
│   ├── integration/
│   │   ├── test_api_subscriptions.py
│   │   ├── test_api_webhooks.py
│   │   └── test_api_health.py
│   └── e2e/
│       └── test_subscription_lifecycle.py
├── infra/
│   ├── docker/
│   │   ├── Dockerfile.api
│   │   ├── Dockerfile.worker
│   │   └── docker-compose.yml
│   ├── nginx/
│   │   └── nginx.conf
│   └── k8s/                     # Optional: manifests if K8s chosen
├── scripts/
│   ├── bootstrap.sh             # First-run setup
│   ├── migrate.sh               # Run Alembic upgrade head
│   └── seed.sh                  # Insert test fixtures
├── .github/
│   └── workflows/
│       ├── ci.yml               # Lint + test on PR
│       └── deploy.yml           # Build + push + SSH deploy on main merge
├── docs/
│   └── ARCHITECTURE.md          # This file
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```

---

## 5. Core Modules

| Module | Purpose |
|---|---|
| `api/app.py` | FastAPI factory; mounts routers; registers middleware |
| `api/dependencies.py` | `get_db()`, `get_current_user()` — injected per-request |
| `core/config.py` | All env vars; validated at startup; fail-fast if missing |
| `core/security.py` | `create_token()`, `verify_token()`, `hash_password()` |
| `workers/celery_app.py` | Celery instance; beat schedule; task routing |
| `workers/billing.py` | **Critical**: idempotency enforced via Stripe idempotency keys |
| `services/stripe_client.py` | Thin wrapper; raises `StripeError` → caught in workers |
| `db/session.py` | Connection pool; `AsyncSession`; context manager |

---

## 6. CI/Test Plan

### On every PR
- [ ] `ruff check src/ tests/` — zero violations
- [ ] `mypy src/` — zero type errors
- [ ] `pytest tests/unit/ -x` — all pass
- [ ] `pytest tests/integration/ -x` — all pass (Docker Compose services up)
- [ ] Coverage gate: `--cov-fail-under=80`

### On merge to main
- [ ] All PR checks pass
- [ ] Docker image builds without error
- [ ] `pytest tests/e2e/` against staging environment
- [ ] Stripe sandbox lifecycle test passes

### Pre-deploy (manual gate)
- [ ] `alembic upgrade head` runs clean on staging DB
- [ ] `/health` returns 200
- [ ] Sentry connected and receiving events
- [ ] Rollback tested: `alembic downgrade -1` + previous Docker image runs

### Test fixtures
- `conftest.py`: TestClient, mock Stripe responses, test DB (SQLite for unit, Postgres for integration)
- No real API keys in tests — all mocked via `pytest-mock`

---

## 7. Deployment Steps

### First Deploy
1. Provision VPS (Ubuntu 22.04, 4 vCPU, 8GB RAM minimum)
2. Install: Docker Engine, Docker Compose plugin, git
3. Clone repo: `git clone <repo> /opt/production-line`
4. Copy `.env.example` → `.env`; fill all values
5. `./scripts/bootstrap.sh` — generates secrets, pulls images
6. `./scripts/migrate.sh` — runs `alembic upgrade head`
7. `docker compose up -d`
8. `./scripts/seed.sh` — optional test fixtures
9. Confirm `/health` → 200
10. Point DNS → VPS IP; Nginx handles TLS (Certbot)

### Rolling Update (CI/CD)
1. GitHub Actions builds Docker image on merge to `main`
2. Pushes image to registry (GHCR) tagged with commit SHA
3. SSH to VPS: `docker compose pull && docker compose up -d --no-deps api`
4. Workers updated: `docker compose up -d --no-deps worker`
5. Health check passes → deployment marked green
6. On failure: re-deploy previous SHA image

### Rollback
1. `docker compose pull <registry>/<image>:<previous-sha>`
2. `docker compose up -d --no-deps api worker`
3. If migration needed: `alembic downgrade -1`

### Secrets Management
- Env vars injected via `.env` file (not committed)
- Rotate: update `.env`, `docker compose up -d` (zero-downtime for stateless services)
- Stripe keys: webhook secret stored separately, rotated via Stripe dashboard + env update
