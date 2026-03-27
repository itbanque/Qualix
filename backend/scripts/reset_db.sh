#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

SEED_DB=false
SKIP_CONFIRM=false

usage() {
  cat <<'EOF'
Usage: ./scripts/reset_db.sh [--seed] [--yes]

Destructive local database reset for the backend.

Options:
  --seed   Reseed the database after reset
  --yes    Skip the confirmation prompt
  --help   Show this message
EOF
}

for arg in "$@"; do
  case "$arg" in
    --seed)
      SEED_DB=true
      ;;
    --yes)
      SKIP_CONFIRM=true
      ;;
    --help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ ! -f ".env" ]]; then
  echo ".env not found in $ROOT_DIR" >&2
  exit 1
fi

if ! command -v psql >/dev/null 2>&1; then
  echo "psql is required but was not found on PATH" >&2
  exit 1
fi

if [[ "$SKIP_CONFIRM" != true ]]; then
  echo "This will permanently delete all data from users, orgs, org_members, and projects."
  read -r -p "Continue? [y/N] " reply
  if [[ ! "$reply" =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 0
  fi
fi

set -a
source ".env"
set +a

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is not set in .env" >&2
  exit 1
fi

echo "Resetting database tables..."
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -c "TRUNCATE TABLE projects, org_members, orgs, users RESTART IDENTITY CASCADE;"

echo "Running migrations..."
if [[ -x ".venv/bin/alembic" ]]; then
  ./.venv/bin/alembic upgrade head
else
  uv run alembic upgrade head
fi

if [[ "$SEED_DB" == true ]]; then
  echo "Seeding database..."
  if [[ -x ".venv/bin/python" ]]; then
    ./.venv/bin/python -m scripts.seed
  else
    uv run python -m scripts.seed
  fi
fi

echo "Database reset complete."
