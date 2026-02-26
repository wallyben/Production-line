#!/usr/bin/env bash
set -euo pipefail

echo "==> Checking .env..."
if [ ! -f .env ]; then
  cp .env.example .env
  echo "  Created .env from .env.example — fill in values before continuing"
  exit 1
fi

echo "==> Generating SECRET_KEY if unset..."
if grep -q "change-me" .env; then
  KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
  sed -i "s/change-me-min-32-chars-random-string/$KEY/" .env
  echo "  SECRET_KEY generated"
fi

echo "==> Pulling Docker images..."
docker compose -f infra/docker/docker-compose.yml pull

echo "==> Done. Run: ./scripts/migrate.sh && docker compose -f infra/docker/docker-compose.yml up -d"
