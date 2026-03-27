import pytest
from fastapi.responses import JSONResponse

from app.api.v1.routes.auth import email as email_routes
from app.api.v1.routes.auth import google as google_routes
from app.services.auth import AuthService
from app.services.user import UserService


pytestmark = pytest.mark.asyncio


async def test_register_user_success(client, monkeypatch, user_factory):
    user = user_factory()

    async def fake_get_by_email(db, email):
        return None

    async def fake_create_local(db, user_create):
        assert user_create.email == "new@example.com"
        return user

    monkeypatch.setattr(UserService, "get_by_email", fake_get_by_email)
    monkeypatch.setattr(UserService, "create_local", fake_create_local)

    response = await client.post(
        "/v1/user/email/register",
        json={"email": "new@example.com", "full_name": "New User", "password": "password123"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == user.email


async def test_register_user_existing_email(client, monkeypatch, user_factory):
    async def fake_get_by_email(db, email):
        return user_factory(email=email)

    monkeypatch.setattr(UserService, "get_by_email", fake_get_by_email)

    response = await client.post(
        "/v1/user/email/register",
        json={"email": "new@example.com", "full_name": "New User", "password": "password123"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "User with this email already exists"


async def test_email_login_success(client, monkeypatch, user_factory):
    async def fake_authenticate_user(db, email, password):
        return user_factory(email=email)

    monkeypatch.setattr(AuthService, "authenticate_user", fake_authenticate_user)
    monkeypatch.setattr(AuthService, "create_access_token", lambda data: "jwt-token")

    response = await client.post("/v1/user/email/login", params={"email": "user@example.com", "password": "password123"})

    assert response.status_code == 200
    assert response.json()["access_token"] == "jwt-token"


async def test_email_login_failure(client, monkeypatch):
    async def fake_authenticate_user(db, email, password):
        return None

    monkeypatch.setattr(AuthService, "authenticate_user", fake_authenticate_user)

    response = await client.post("/v1/user/email/login", params={"email": "user@example.com", "password": "wrong"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


async def test_google_login(client, monkeypatch):
    class FakeProvider:
        async def authorize_redirect(self, request, redirect_uri):
            return JSONResponse({"redirect_uri": redirect_uri})

    monkeypatch.setattr(google_routes, "get_oauth_provider", lambda name: FakeProvider())

    response = await client.get("/v1/user/google/login")

    assert response.status_code == 200
    assert "redirect_uri" in response.json()


async def test_google_callback_existing_user(client, monkeypatch, user_factory):
    class FakeProvider:
        async def authorize_access_token(self, request):
            return {"access_token": "provider-token"}

        async def parse_id_token(self, request, token):
            return {"email": "user@example.com", "name": "User", "sub": "google-sub"}

    existing_user = user_factory()

    async def fake_get_by_email(db, email):
        return existing_user

    async def fake_create_oauth(db, email, full_name, provider, sub):
        raise AssertionError("should not create oauth user when user exists")

    monkeypatch.setattr(google_routes, "get_oauth_provider", lambda name: FakeProvider())
    monkeypatch.setattr(UserService, "get_by_email", fake_get_by_email)
    monkeypatch.setattr(UserService, "create_oauth", fake_create_oauth)
    monkeypatch.setattr(AuthService, "create_access_token", lambda data: "jwt-token")

    response = await client.get("/v1/user/google/callback")

    assert response.status_code == 200
    assert response.json()["access_token"] == "jwt-token"


async def test_google_callback_creates_new_user(client, monkeypatch, user_factory):
    class FakeProvider:
        async def authorize_access_token(self, request):
            return {"access_token": "provider-token"}

        async def parse_id_token(self, request, token):
            return {"email": "new@example.com", "name": "New User", "sub": "google-sub"}

    new_user = user_factory(email="new@example.com")

    async def fake_get_by_email(db, email):
        return None

    async def fake_create_oauth(db, email, full_name, provider, sub):
        return new_user

    monkeypatch.setattr(google_routes, "get_oauth_provider", lambda name: FakeProvider())
    monkeypatch.setattr(UserService, "get_by_email", fake_get_by_email)
    monkeypatch.setattr(UserService, "create_oauth", fake_create_oauth)
    monkeypatch.setattr(AuthService, "create_access_token", lambda data: "jwt-token")

    response = await client.get("/v1/user/google/callback")

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


async def test_google_callback_invalid_identity(client, monkeypatch):
    class FakeProvider:
        async def authorize_access_token(self, request):
            return {"access_token": "provider-token"}

        async def parse_id_token(self, request, token):
            return {"name": "No Email"}

    monkeypatch.setattr(google_routes, "get_oauth_provider", lambda name: FakeProvider())

    response = await client.get("/v1/user/google/callback")

    assert response.status_code == 400
    assert response.json()["detail"] == "Google auth failed"
