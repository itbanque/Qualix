# Database Seeding Guide

This guide explains how to run the seed script to initialize the database with test data.

## Prerequisites

1. Database must be running (PostgreSQL via Docker Compose)
2. Backend dependencies installed (`uv sync`)
3. Environment variables configured (`.env` file)
4. Migrations executed (`uv run alembic upgrade head`)

## Running the Seed Script

### Method 1: Direct Python Execution

```bash
cd backend
python -m scripts.seed
```

### Method 2: Using uv

```bash
cd backend
uv run python -m scripts.seed
```

## Generated Test Data

The seed script creates:

### Users (5 total)
- **alice@example.com** - Alice Johnson (Creator of TechCorp)
- **bob@example.com** - Bob Smith (Creator of DesignStudio)
- **charlie@example.com** - Charlie Brown (Creator of DataSystems)
- **diana@example.com** - Diana Prince
- **evan@example.com** - Evan Davis

All users have password: `password123`

### Organizations (3 total)

#### 1. TechCorp
- **Creator:** Alice Johnson
- **Description:** A leading technology company
- **Members:**
  - Bob Smith (owner)
  - Charlie Brown (member)
  - Diana Prince (viewer)
- **Projects:**
  - Mobile App Redesign
  - Backend API Migration

#### 2. DesignStudio
- **Creator:** Bob Smith
- **Description:** Creative design agency
- **Members:**
  - Alice Johnson (member)
  - Charlie Brown (owner)
  - Evan Davis (member)
- **Projects:**
  - Brand Identity
  - Website Redesign

#### 3. DataSystems
- **Creator:** Charlie Brown
- **Description:** Data analytics and systems company
- **Members:**
  - Alice Johnson (viewer)
  - Bob Smith (member)
  - Diana Prince (owner)
- **Projects:**
  - Data Pipeline
  - Analytics Dashboard

### Projects (6 total)
- Mobile App Redesign (TechCorp)
- Backend API Migration (TechCorp)
- Brand Identity (DesignStudio)
- Website Redesign (DesignStudio)
- Data Pipeline (DataSystems)
- Analytics Dashboard (DataSystems)

## Member Roles

- **Owner:** Can manage organization, invite/remove members, manage projects
- **Member:** Can view and edit projects, moderate content
- **Viewer:** Read-only access to organization and projects

## Idempotency

The seed script is idempotent. If you run it multiple times:
- It checks if users already exist
- If they do, it skips seeding to prevent duplicates
- You can safely run it multiple times

To reseed the database, delete all data from tables or recreate the database:

```bash
# Option 1: Drop and recreate database (if using Docker)
docker compose down -v
docker compose up -d
uv run alembic upgrade head
uv run python -m scripts.seed

# Option 2: Clear tables in existing database
# Login to psql and run:
# TRUNCATE TABLE projects, org_members, orgs, users CASCADE;
```

### Method 3: Reset script

```bash
cd backend
./scripts/reset_db.sh --seed
```

Use `--yes` to skip the confirmation prompt:

```bash
cd backend
./scripts/reset_db.sh --seed --yes
```

## Testing

After seeding, test the setup:

```bash
# Start the backend server
python -m app.main

# Authenticate with a test user
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "password123"
  }'

# List organizations for current user
curl -X GET http://localhost:8000/v1/orgs \
  -H "Authorization: Bearer <token>"
```

## Customization

To customize the seed data, edit `backend/scripts/seed.py`:

1. Modify `users_data` list to add/change users
2. Modify `orgs_data` list to add/change organizations
3. Modify member role assignments (the tuples with role names)
4. Modify `projects_data` list to add/change projects
5. Re-run the seed script

## Troubleshooting

### "Database already seeded" error
This means users already exist. Delete them first or use a fresh database.

### "ImportError: cannot import name 'Base'"
Make sure you're running from the `backend` directory and all dependencies are installed.

### Connection refused
Ensure PostgreSQL is running:
```bash
docker compose up -d postgres
```

### Relations don't exist
Run migrations first:
```bash
uv run alembic upgrade head
```

## Related Commands

```bash
# See database schema
psql $DATABASE_URL -c "\dt"

# View users
psql $DATABASE_URL -c "SELECT * FROM users;"

# View organizations
psql $DATABASE_URL -c "SELECT * FROM orgs;"

# View org members with roles
psql $DATABASE_URL -c "SELECT u.email, o.name, om.role FROM org_members om JOIN users u ON om.user_id = u.id JOIN orgs o ON om.org_id = o.id;"

# Clear and reseed (destructive)
psql $DATABASE_URL -c "TRUNCATE TABLE projects, org_members, orgs, users CASCADE;"
python -m scripts.seed
```
