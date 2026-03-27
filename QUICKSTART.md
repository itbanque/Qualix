# Quick Start Guide - Setting Up and Seeding the Database

## Step 1: Environment Setup

### Create .env file
```bash
cd backend
cp .env.example .env
```

Then edit `.env` with your values:
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/qualix
SECRET_KEY=your-secret-key-here
GOOGLE_CLIENT_ID=your-google-id
GOOGLE_CLIENT_SECRET=your-google-secret
GITHUB_CLIENT_ID=your-github-id
GITHUB_CLIENT_SECRET=your-github-secret
```

### Start PostgreSQL (if using Docker)
```bash
# From project root
docker compose up -d postgres
```

## Step 2: Install Dependencies

```bash
# From backend directory
uv sync
```

## Step 3: Run Database Migrations

```bash
# From backend directory
uv run alembic upgrade head
```

This creates all necessary tables (users, orgs, org_members, projects).

## Step 4: Seed the Database

```bash
# From backend directory
uv run python -m scripts.seed
```

Expected output:
```
🌱 Starting database seeding...

📝 Creating test users...
✅ Created 5 users

🏢 Creating test organizations...
✅ Created 3 organizations

👥 Adding members to organizations with roles...
  • TechCorp: Added 3 members
  • DesignStudio: Added 3 members
  • DataSystems: Added 3 members

📊 Creating test projects...
✅ Created 6 projects

============================================================
✨ Database seeding completed successfully!
============================================================
```

## Step 5: Start the Backend Server

```bash
# From backend directory
uv run python -m app.main

# Or with uvicorn directly:
uv run uvicorn app.main:app --reload
```

Server will be available at `http://localhost:8000`

## Testing the Setup

### 1. Authenticate with a test user
```bash
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "password123"
  }'
```

This returns a JWT token. Copy the `access_token`.

### 2. List your organizations
```bash
curl -X GET http://localhost:8000/v1/orgs \
  -H "Authorization: Bearer <paste-token-here>"
```

### 3. Get organization details
```bash
curl -X GET http://localhost:8000/v1/orgs/1 \
  -H "Authorization: Bearer <paste-token-here>"
```

### 4. List projects in an organization
```bash
curl -X GET http://localhost:8000/v1/orgs/1 \
  -H "Authorization: Bearer <paste-token-here>"
```

## Test Users and Data

After seeding, you have:

**Users:**
- alice@example.com / password123 (Creator of TechCorp, member of DesignStudio and DataSystems)
- bob@example.com / password123 (Creator of DesignStudio, member of TechCorp and DataSystems)
- charlie@example.com / password123 (Creator of DataSystems, member of TechCorp and DesignStudio)
- diana@example.com / password123 (Member of TechCorp and DataSystems)
- evan@example.com / password123 (Member of DesignStudio)

**Organizations:**
- TechCorp (Alice is creator, 3 members with different roles)
- DesignStudio (Bob is creator, 3 members with different roles)
- DataSystems (Charlie is creator, 3 members with different roles)

**Roles:**
- owner: Full admin rights for org
- member: Can view org and projects, but cannot create projects or manage org settings
- viewer: Read-only access

## Troubleshooting

### uv sync fails
```bash
# Refresh the lockfile and sync again
uv lock
uv sync
```

### Database connection error
```bash
# Check if PostgreSQL is running
docker compose ps

# Start it if needed
docker compose up -d postgres

# Check connection
psql $DATABASE_URL
```

### Alembic migration fails
```bash
# Check migration status
uv run alembic current

# If stuck, view available migrations
uv run alembic history

# You may need to downgrade and upgrade again
uv run alembic downgrade base
uv run alembic upgrade head
```

### Seed script fails with "Database already seeded"
This is normal if you've run it before. Options:

```bash
# Option 1: Use a fresh database
docker compose down -v
docker compose up -d postgres
uv run alembic upgrade head
uv run python -m scripts.seed

# Option 2: Clear tables manually
psql $DATABASE_URL -c "TRUNCATE TABLE projects, org_members, orgs, users CASCADE;"
uv run python -m scripts.seed
```

## Database Queries for Inspection

```bash
# List all users
psql $DATABASE_URL -c "SELECT id, email, full_name, is_active FROM users;"

# List all organizations
psql $DATABASE_URL -c "SELECT id, name, description, created_by FROM orgs;"

# List organization members with roles
psql $DATABASE_URL -c "
  SELECT o.name as org, u.email, om.role
  FROM org_members om
  JOIN users u ON om.user_id = u.id
  JOIN orgs o ON om.org_id = o.id
  ORDER BY o.name, om.role;
"

# List all projects
psql $DATABASE_URL -c "SELECT id, name, description, org_id FROM projects;"
```

## API Documentation

Once the server is running, view interactive API docs:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Next Steps

1. **Frontend Development**: Connect to the backend API
2. **Role-Based Authorization**: Expand owner/member/viewer permission enforcement beyond the current project creation rule
3. **Project Features**: Add quality control specific features (inspections, reports, etc.)
4. **Testing**: Write tests for the authentication and org management flows
