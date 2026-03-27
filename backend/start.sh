#!/usr/bin/env bash

set -a
source .env
set +a

exec uv run uvicorn app.main:app --reload
