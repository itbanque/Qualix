import pytest

from app.api import deps
from app.api.v1.routes import project as project_routes
from app.main import app


pytestmark = pytest.mark.asyncio


async def test_create_project_forbidden(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_by_public_id(db, org_public_id):
        return org_factory(public_id=str(org_public_id))

    async def fake_is_user_owner(db, org_id, user_id):
        return False

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.org_service, "get_org_by_public_id", fake_get_org_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_owner", fake_is_user_owner)

    response = await client.post("/v1/projects/", json={"name": "One", "description": "D", "org_id": org_public_id})

    assert response.status_code == 403


async def test_create_project_success(client, monkeypatch, user_factory, project_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_by_public_id(db, org_public_id):
        return org_factory(public_id=str(org_public_id))

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_create_project(db, project_in, org):
        return project_factory(name=project_in.name, org_public_id=str(project_in.org_id))

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.org_service, "get_org_by_public_id", fake_get_org_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(project_routes.project_service, "create_project", fake_create_project)

    response = await client.post("/v1/projects/", json={"name": "One", "description": "D", "org_id": org_public_id})

    assert response.status_code == 200
    assert response.json()["name"] == "One"


async def test_create_project_validation_error(client, monkeypatch, user_factory, org_factory):
    org_public_id = "00000000-0000-0000-0000-000000000101"

    async def fake_current_user():
        return user_factory()

    async def fake_get_org_by_public_id(db, org_public_id):
        return org_factory(public_id=str(org_public_id))

    async def fake_is_user_owner(db, org_id, user_id):
        return True

    async def fake_create_project(db, project_in, org):
        raise ValueError("Project name already exists in this organization")

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.org_service, "get_org_by_public_id", fake_get_org_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_owner", fake_is_user_owner)
    monkeypatch.setattr(project_routes.project_service, "create_project", fake_create_project)

    response = await client.post("/v1/projects/", json={"name": "One", "description": "D", "org_id": org_public_id})

    assert response.status_code == 400


async def test_get_project_not_found(client, monkeypatch, user_factory):
    async def fake_current_user():
        return user_factory()

    async def fake_get_by_public_id(db, public_id):
        return None

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.crud_project, "get_by_public_id", fake_get_by_public_id)

    response = await client.get("/v1/projects/00000000-0000-0000-0000-000000000201")

    assert response.status_code == 404


async def test_get_project_forbidden(client, monkeypatch, user_factory, project_factory):
    async def fake_current_user():
        return user_factory()

    async def fake_get_by_public_id(db, public_id):
        return project_factory(public_id=str(public_id))

    async def fake_is_user_in_org(db, org_id, user_id):
        return False

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.crud_project, "get_by_public_id", fake_get_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_in_org", fake_is_user_in_org)

    response = await client.get("/v1/projects/00000000-0000-0000-0000-000000000201")

    assert response.status_code == 403


async def test_get_project_success(client, monkeypatch, user_factory, project_factory):
    project = project_factory(id=1, public_id="00000000-0000-0000-0000-000000000201")

    async def fake_current_user():
        return user_factory()

    async def fake_get_by_public_id(db, public_id):
        return project

    async def fake_is_user_in_org(db, org_id, user_id):
        return True

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.crud_project, "get_by_public_id", fake_get_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_in_org", fake_is_user_in_org)

    response = await client.get("/v1/projects/00000000-0000-0000-0000-000000000201")

    assert response.status_code == 200
    assert response.json()["id"] == "00000000-0000-0000-0000-000000000201"


async def test_update_project_success(client, monkeypatch, user_factory, project_factory):
    project = project_factory(id=1, public_id="00000000-0000-0000-0000-000000000201")

    async def fake_current_user():
        return user_factory()

    async def fake_get_by_public_id(db, public_id):
        return project

    async def fake_is_user_in_org(db, org_id, user_id):
        return True

    async def fake_update_project(db, project, project_in):
        return project_factory(id=project.id, public_id=project.public_id, name=project_in.name)

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.crud_project, "get_by_public_id", fake_get_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_in_org", fake_is_user_in_org)
    monkeypatch.setattr(project_routes.project_service, "update_project", fake_update_project)

    response = await client.put("/v1/projects/00000000-0000-0000-0000-000000000201", json={"name": "Renamed"})

    assert response.status_code == 200
    assert response.json()["name"] == "Renamed"


async def test_delete_project_success(client, monkeypatch, user_factory, project_factory):
    project = project_factory(id=1, public_id="00000000-0000-0000-0000-000000000201")

    async def fake_current_user():
        return user_factory()

    async def fake_get_by_public_id(db, public_id):
        return project

    async def fake_is_user_in_org(db, org_id, user_id):
        return True

    async def fake_delete_project(db, project):
        return project

    app.dependency_overrides[deps.get_current_user] = fake_current_user
    monkeypatch.setattr(project_routes.crud_project, "get_by_public_id", fake_get_by_public_id)
    monkeypatch.setattr(project_routes.org_service, "is_user_in_org", fake_is_user_in_org)
    monkeypatch.setattr(project_routes.project_service, "delete_project", fake_delete_project)

    response = await client.delete("/v1/projects/00000000-0000-0000-0000-000000000201")

    assert response.status_code == 200
    assert response.json()["message"] == "Project deleted successfully"
