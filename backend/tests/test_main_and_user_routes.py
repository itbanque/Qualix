import pytest
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.main import app
from app.api.v1.routes.user import login_for_access_token
from app.services.auth import AuthService


pytestmark = pytest.mark.asyncio


async def test_health(client):
    response = await client.get("/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "qualix"}


async def test_user_token_success(client, monkeypatch, user_factory):
    user = user_factory()

    async def fake_authenticate_user(db, email, password):
        assert email == "user@example.com"
        assert password == "password123"
        return user

    monkeypatch.setattr(AuthService, "authenticate_user", fake_authenticate_user)
    monkeypatch.setattr(AuthService, "create_access_token", lambda data: "jwt-token")

    response = await login_for_access_token(
        form_data=OAuth2PasswordRequestForm(
            username="user@example.com",
            password="password123",
            scope="",
            client_id=None,
            client_secret=None,
        ),
        db=object(),
    )

    assert response == {"access_token": "jwt-token", "token_type": "bearer"}


async def test_user_token_failure(client, monkeypatch):
    async def fake_authenticate_user(db, email, password):
        return None

    monkeypatch.setattr(AuthService, "authenticate_user", fake_authenticate_user)

    with pytest.raises(HTTPException) as exc:
        await login_for_access_token(
            form_data=OAuth2PasswordRequestForm(
                username="user@example.com",
                password="wrong",
                scope="",
                client_id=None,
                client_secret=None,
            ),
            db=object(),
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Incorrect username or password"


async def test_user_me(client, monkeypatch, user_factory):
    user = user_factory()

    async def fake_current_active_user():
        return user

    app.dependency_overrides[AuthService.get_current_active_user] = fake_current_active_user

    response = await client.get("/v1/user/me")

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


async def test_user_me_with_real_auth_dependency(client, monkeypatch, user_factory):
    user = user_factory()
    token = AuthService.create_access_token({"sub": user.email})

    async def fake_get_user_by_email(db, email):
        assert email == user.email
        return user

    monkeypatch.setattr("app.services.auth.get_user_by_email", fake_get_user_by_email)

    response = await client.get("/v1/user/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == user.email
