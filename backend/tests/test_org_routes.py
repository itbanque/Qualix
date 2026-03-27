import pytest

from app.api import deps
from app.api.v1.routes import org as org_routes
from app.main import app


pytestmark = pytest.mark.asyncio


async def test_create_org_success(client, monkeypatch, user_factory, org_factory):
    current_user = user_factory()
    org = org_factory()

    async def fake_current_user():
        return current_user

    async def fake_create_org(db, org_in, current_user):
        return org

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "create_org", fake_create_org)

    response = await client.post("/v1/orgs/", json={"name": "Acme", "description": "Org description"})

    assert response.status_code == 200
    assert response.json()["name"] == "Acme"


async def test_create_org_validation_error(client, monkeypatch, user_factory):
    async def fake_current_user():
        return user_factory()

    async def fake_create_org(db, org_in, current_user):
        raise ValueError("Organization name already exists")

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "create_org", fake_create_org)

    response = await client.post("/v1/orgs/", json={"name": "Acme", "description": "Org description"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Organization name already exists"


async def test_get_my_orgs(client, monkeypatch, user_factory, org_factory):
    async def fake_current_user():
        return user_factory(id=2)

    async def fake_get_orgs_for_user(db, user_id):
        assert user_id == 2
        return [org_factory(id=1), org_factory(id=2, name="Beta")]

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "get_orgs_for_user", fake_get_orgs_for_user)

    response = await client.get("/v1/orgs/")

    assert response.status_code == 200
    assert len(response.json()) == 2


async def test_get_org_forbidden(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(public_id=str(org_public_id))

    async def fake_is_user_in_org(db, org_id, user_id):
        assert org_id == 1
        return False

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "is_user_in_org", fake_is_user_in_org)

    response = await client.get(f"/v1/orgs/{org_public_id}")

    assert response.status_code == 403
    assert response.json()["detail"] == "Not authorized to view this organization"


async def test_get_org_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"
    org = org_factory(
        id=1,
        public_id=org_public_id,
        projects=[
            {
                "public_id": "00000000-0000-0000-0000-000000000210",
                "name": "Project One",
                "description": "Desc",
                "org_public_id": org_public_id,
                "created_at": "2024-01-01T00:00:00Z",
            }
        ],
    )

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_in_org(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_in_org", fake_is_user_in_org)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)

    response = await client.get(f"/v1/orgs/{org_public_id}")

    assert response.status_code == 200
    assert response.json()["id"] == org_public_id
    assert response.json()["projects"][0]["name"] == "Project One"


async def test_get_org_members_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_in_org(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_get_org_members_by_public_id(db, org_public_id):
        return [
            {
                "id": "00000000-0000-0000-0000-000000000001",
                "email": "owner@example.com",
                "full_name": "Owner",
                "role": "owner",
                "is_creator": True,
            }
        ]

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_in_org", fake_is_user_in_org)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "get_org_members_by_public_id", fake_get_org_members_by_public_id)

    response = await client.get(f"/v1/orgs/{org_public_id}/members")

    assert response.status_code == 200
    assert response.json()[0]["role"] == "owner"


async def test_get_org_members_forbidden(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_is_user_in_org(db, org_id, user_id):
        return False

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "is_user_in_org", fake_is_user_in_org)

    response = await client.get(f"/v1/orgs/{org_public_id}/members")

    assert response.status_code == 403
    assert response.json()["detail"] == "Not authorized to view this organization"


async def test_invite_org_users_not_owner(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return False

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(public_id=str(org_public_id))

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)

    response = await client.post(f"/v1/orgs/{org_public_id}/invite", json={"members": [{"email": "a@example.com", "role": "member"}]})

    assert response.status_code == 403


async def test_invite_org_users_missing_org(client, monkeypatch, user_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return None

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)

    response = await client.post(f"/v1/orgs/{org_public_id}/invite", json={"members": [{"email": "a@example.com", "role": "member"}]})

    assert response.status_code == 404


async def test_invite_org_users_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_invite_users(db, org, members):
        assert members[0]["email"] == "a@example.com"
        return org

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "invite_users", fake_invite_users)

    response = await client.post(f"/v1/orgs/{org_public_id}/invite", json={"members": [{"email": "a@example.com", "role": "member"}]})

    assert response.status_code == 200
    assert response.json()["id"] == org_public_id


async def test_update_org_member_role_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"
    member_public_id = "00000000-0000-0000-0000-000000000002"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_update_member_role(db, org, member_public_id, role):
        assert str(member_public_id) == member_public_id
        assert role == "viewer"
        return [{"id": member_public_id, "email": "member@example.com", "full_name": "Member", "role": "viewer", "is_creator": False}]

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "update_member_role", fake_update_member_role)

    response = await client.put(f"/v1/orgs/{org_public_id}/members/{member_public_id}", json={"role": "viewer"})

    assert response.status_code == 200
    assert response.json()[0]["role"] == "viewer"


async def test_delete_org_member_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"
    member_public_id = "00000000-0000-0000-0000-000000000002"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_remove_member(db, org, member_public_id):
        assert str(member_public_id) == member_public_id
        return []

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "remove_member", fake_remove_member)

    response = await client.delete(f"/v1/orgs/{org_public_id}/members/{member_public_id}")

    assert response.status_code == 200
    assert response.json() == []


async def test_update_org_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_update_org(db, org, org_in):
        return org_factory(id=org.id, public_id=org.public_id, name=org_in.name)

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "update_org", fake_update_org)

    response = await client.put(f"/v1/orgs/{org_public_id}", json={"name": "Renamed Org"})

    assert response.status_code == 200
    assert response.json()["name"] == "Renamed Org"


async def test_delete_org_success(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_get_org_with_projects_by_public_id(db, org_public_id):
        return org_factory(id=1, public_id=str(org_public_id))

    async def fake_delete_org(db, org):
        return org

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(org_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(org_routes.org_service, "get_org_with_projects_by_public_id", fake_get_org_with_projects_by_public_id)
    monkeypatch.setattr(org_routes.org_service, "delete_org", fake_delete_org)

    response = await client.delete(f"/v1/orgs/{org_public_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Organization deleted successfully"
