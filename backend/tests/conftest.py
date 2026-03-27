from datetime import datetime, timezone
from pathlib import Path
import sys
from types import SimpleNamespace

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import get_db
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def disable_startup_db_work():
    app.router.on_startup.clear()


@pytest.fixture
def fake_db():
    return object()


@pytest.fixture
async def client(fake_db):
    async def override_get_db():
        yield fake_db

    app.dependency_overrides[get_db] = override_get_db
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def user_factory():
    def _make_user(**overrides):
        base = {
            "id": 1,
            "public_id": "00000000-0000-0000-0000-000000000001",
            "email": "user@example.com",
            "full_name": "Test User",
            "hashed_password": "hashed",
            "is_active": True,
            "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
        }
        base.update(overrides)
        return SimpleNamespace(**base)

    return _make_user


@pytest.fixture
def org_factory():
    def _make_org(**overrides):
        base = {
            "id": 1,
            "public_id": "00000000-0000-0000-0000-000000000101",
            "name": "Acme",
            "description": "Org description",
            "created_by": 1,
            "creator_public_id": "00000000-0000-0000-0000-000000000001",
            "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
            "members": [],
            "projects": [],
        }
        base.update(overrides)
        return SimpleNamespace(**base)

    return _make_org


@pytest.fixture
def project_factory():
    def _make_project(**overrides):
        base = {
            "id": 1,
            "public_id": "00000000-0000-0000-0000-000000000201",
            "name": "Project One",
            "description": "Project description",
            "org_id": 1,
            "org_public_id": "00000000-0000-0000-0000-000000000101",
            "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
        }
        base.update(overrides)
        return SimpleNamespace(**base)

    return _make_project
