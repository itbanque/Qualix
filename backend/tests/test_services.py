from datetime import timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.services.auth import AuthService
from app.services.auth import google_oauth
from app.services.org import OrgService
from app.services.project import ProjectService
from app.services.user import UserService


@pytest.mark.asyncio
async def test_authenticate_user_success(monkeypatch, user_factory):
    user = user_factory(hashed_password="hashed")

    async def fake_get_user_by_email(db, email):
        return user

    monkeypatch.setattr("app.services.auth.get_user_by_email", fake_get_user_by_email)
    monkeypatch.setattr("app.services.auth.verify_password", lambda plain, hashed: True)

    assert await AuthService.authenticate_user(object(), "user@example.com", "password123") is user


@pytest.mark.asyncio
async def test_authenticate_user_rejects_missing_password(monkeypatch, user_factory):
    async def fake_get_user_by_email(db, email):
        return user_factory(hashed_password=None)

    monkeypatch.setattr("app.services.auth.get_user_by_email", fake_get_user_by_email)

    assert await AuthService.authenticate_user(object(), "user@example.com", "password123") is None


def test_create_access_token_with_custom_expiry():
    token = AuthService.create_access_token({"sub": "user@example.com"}, expires_delta=timedelta(minutes=1))

    assert isinstance(token, str)
    assert token


@pytest.mark.asyncio
async def test_get_current_user_invalid_token():
    with pytest.raises(HTTPException) as exc:
        await AuthService.get_current_user(token="bad-token", db=object())

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_active_user_rejects_inactive():
    with pytest.raises(HTTPException) as exc:
        await AuthService.get_current_active_user(current_user=SimpleNamespace(is_active=False))

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_org_service_invite_users_rejects_unknown_email(monkeypatch, org_factory):
    async def fake_get_by_email(db, email):
        return None

    monkeypatch.setattr("app.services.org.crud_user.get_by_email", fake_get_by_email)

    with pytest.raises(ValueError, match="does not exist"):
        await OrgService.invite_users(
            object(),
            org=org_factory(),
            members=[{"email": "missing@example.com", "role": "member"}],
        )


@pytest.mark.asyncio
async def test_org_service_invite_users_resolves_email(monkeypatch, org_factory, user_factory):
    captured = {}

    async def fake_get_by_email(db, email):
        return user_factory(id=7, email=email)

    async def fake_add_members(db, org, members):
        captured["members"] = members
        return org

    monkeypatch.setattr("app.services.org.crud_user.get_by_email", fake_get_by_email)
    monkeypatch.setattr("app.services.org.crud_org.add_members", fake_add_members)

    org = await OrgService.invite_users(
        object(),
        org=org_factory(),
        members=[{"email": "member@example.com", "role": "viewer"}],
    )

    assert org.id == 1
    assert captured["members"] == [{"user_id": 7, "role": "viewer"}]


@pytest.mark.asyncio
async def test_org_service_is_user_in_org(monkeypatch, org_factory, user_factory):
    async def fake_get_org_with_projects(db, org_id):
        return org_factory(created_by=10, members=[user_factory(id=20), user_factory(id=30)])

    monkeypatch.setattr("app.services.org.crud_org.get_org_with_projects", fake_get_org_with_projects)

    assert await OrgService.is_user_in_org(object(), org_id=1, user_id=10) is True
    assert await OrgService.is_user_in_org(object(), org_id=1, user_id=20) is True
    assert await OrgService.is_user_in_org(object(), org_id=1, user_id=99) is False


@pytest.mark.asyncio
async def test_org_service_is_user_owner(monkeypatch, org_factory):
    async def fake_get_org(db, id):
        return org_factory(created_by=10)

    async def fake_get_user_role(db, org_id, user_id):
        return "owner" if user_id == 20 else "member"

    monkeypatch.setattr("app.services.org.crud_org.get", fake_get_org)
    monkeypatch.setattr("app.services.org.crud_org.get_user_role", fake_get_user_role)

    assert await OrgService.is_user_owner(object(), org_id=1, user_id=10) is True
    assert await OrgService.is_user_owner(object(), org_id=1, user_id=20) is True
    assert await OrgService.is_user_owner(object(), org_id=1, user_id=30) is False


@pytest.mark.asyncio
async def test_project_service_create_project_missing_org(monkeypatch):
    async def fake_get_org_by_public_id(db, public_id):
        return None

    monkeypatch.setattr("app.services.project.crud_org.get_by_public_id", fake_get_org_by_public_id)

    with pytest.raises(ValueError, match="Organization not found"):
        await ProjectService.create_project(
            object(),
            project_in=SimpleNamespace(name="One", org_id="00000000-0000-0000-0000-000000000101"),
        )


@pytest.mark.asyncio
async def test_project_service_create_project_duplicate(monkeypatch, org_factory, project_factory):
    async def fake_get_org_by_public_id(db, public_id):
        return org_factory(id=1, public_id=str(public_id))

    async def fake_get_by_name_and_org(db, name, org_id):
        return project_factory(name=name, org_id=org_id)

    monkeypatch.setattr("app.services.project.crud_org.get_by_public_id", fake_get_org_by_public_id)
    monkeypatch.setattr("app.services.project.crud_project.get_by_name_and_org", fake_get_by_name_and_org)

    with pytest.raises(ValueError, match="already exists"):
        await ProjectService.create_project(
            object(),
            project_in=SimpleNamespace(name="One", org_id="00000000-0000-0000-0000-000000000101"),
        )


@pytest.mark.asyncio
async def test_project_service_update_project_duplicate_name(monkeypatch, project_factory):
    project = project_factory(id=1, name="Old", org_id=2)

    async def fake_get_by_name_and_org(db, name, org_id):
        return project_factory(id=9, name=name, org_id=org_id)

    monkeypatch.setattr("app.services.project.crud_project.get_by_name_and_org", fake_get_by_name_and_org)

    with pytest.raises(ValueError, match="already exists"):
        await ProjectService.update_project(
            object(),
            project=project,
            project_in=SimpleNamespace(name="New"),
        )


@pytest.mark.asyncio
async def test_user_service_wrappers(monkeypatch, user_factory):
    user = user_factory()

    async def fake_get_user_by_email(db, email):
        return user

    async def fake_create_user(db, user_create):
        return user

    async def fake_create_user_oauth(db, email, full_name, provider, sub):
        return user

    monkeypatch.setattr("app.services.user.crud.get_user_by_email", fake_get_user_by_email)
    monkeypatch.setattr("app.services.user.crud.create_user", fake_create_user)
    monkeypatch.setattr("app.services.user.crud.create_user_oauth", fake_create_user_oauth)

    assert await UserService.get_by_email(object(), "user@example.com") is user
    assert await UserService.create_local(object(), SimpleNamespace()) is user
    assert await UserService.create_oauth(object(), "user@example.com", "User", "google", "sub") is user


def test_google_oauth_provider_names():
    assert google_oauth.get_provider_names() == ["google", "github"]


def test_google_oauth_provider_rejects_unknown():
    with pytest.raises(ValueError, match="Unsupported OAuth provider"):
        google_oauth.get_oauth_provider("unknown")
