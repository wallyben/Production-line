.PHONY: up down migrate lint typecheck test load-test build

up:
	docker compose up -d postgres redis
	alembic upgrade head
	docker compose up -d app worker beat

down:
	docker compose down

migrate:
	alembic upgrade head

lint:
	ruff check app/ tests/
	ruff format --check app/ tests/

typecheck:
	mypy app/

test:
	pytest tests/unit tests/integration -v

load-test:
	locust -f tests/load/locustfile.py --headless -u 500 -r 50 -t 60s --host http://localhost:8000

security:
	bandit -r app/ -ll
	pip-audit

build:
	docker build --target production -t revenue-system:local .
