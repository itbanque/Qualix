# Qualix

Quality control backend (FastAPI + PostgreSQL + OAuth + JWT)

## Setup

### Local Development
1. Install dependencies: `uv sync`
2. Copy environment file: `cp .env.example .env` and configure
3. Run app: `uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

### Docker
1. From root: `docker compose up --build`
2. Backend at http://localhost:8000
3. DB at localhost:5432

## API Endpoints

### Health
- `GET /`
  Returns service health: `{"status": "ok", "service": "qualix"}`

### User
- `POST /v1/user/token`
  Form-based login using `username` and `password`. Returns a bearer token.
- `GET /v1/user/me`
  Returns the currently authenticated user. User `id` values are UUIDs.
- `POST /v1/user/email/register`
  Registers a local user with email and password.
- `POST /v1/user/email/login`
  Logs in a local user with `email` and `password`. Returns a bearer token.
- `GET /v1/user/google/login`
  Starts the Google OAuth flow.
- `GET /v1/user/google/callback`
  Handles the Google OAuth callback and returns a bearer token.

### Organizations
- `POST /v1/orgs/`
  Creates an organization for the current user. Organization `id` values are UUIDs.
- `GET /v1/orgs/`
  Lists all organizations the current user can access as owner, member, or viewer.
- `GET /v1/orgs/{org_id}`
  Returns a single organization together with its projects if the current user can access that organization. `org_id` is a UUID.
- `PUT /v1/orgs/{org_id}`
  Updates an organization if the current user is the creator.
- `DELETE /v1/orgs/{org_id}`
  Deletes an organization if the current user is the creator.
- `POST /v1/orgs/{org_id}/invite`
  Invites existing users to an organization by email.
  Supported roles: `owner`, `member`, `viewer`.
  Example payload:

```json
{
  "members": [
    { "email": "alice@example.com", "role": "owner" },
    { "email": "bob@example.com", "role": "member" },
    { "email": "charlie@example.com", "role": "viewer" }
  ]
}
```

### Projects
- `POST /v1/projects/`
  Creates a project in an organization if the current user is an owner of that organization. The request body uses the organization's UUID in `org_id`.
- `GET /v1/projects/{project_id}`
  Returns a project if the current user is authorized for its organization. `project_id` is a UUID.
- `PUT /v1/projects/{project_id}`
  Updates a project if the current user is authorized for its organization.
- `DELETE /v1/projects/{project_id}`
  Deletes a project if the current user is authorized for its organization.

## DB Migration

- `uv run alembic upgrade head`
