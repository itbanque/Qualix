"""
Database seeding script for initial test data.

Run with: python -m scripts.seed
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import app
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.user import get_password_hash
from app.db.session import AsyncSessionLocal, engine
from app.models import Base, Org, Project, User
from app.models.org_member import org_members


async def seed_database():
    """Seed the database with test data."""

    async with AsyncSessionLocal() as session:
        # Create tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        # Check if data already exists
        result = await session.execute(select(User))
        existing_users = result.scalars().all()
        if existing_users:
            print("Database already seeded with users. Skipping...")
            return

        print("🌱 Starting database seeding...\n")

        # ==========================================
        # Create Test Users
        # ==========================================
        print("📝 Creating test users...")

        users_data = [
            {
                "email": "alice@example.com",
                "full_name": "Alice Johnson",
                "password": "password123",
            },
            {
                "email": "bob@example.com",
                "full_name": "Bob Smith",
                "password": "password123",
            },
            {
                "email": "charlie@example.com",
                "full_name": "Charlie Brown",
                "password": "password123",
            },
            {
                "email": "diana@example.com",
                "full_name": "Diana Prince",
                "password": "password123",
            },
            {
                "email": "evan@example.com",
                "full_name": "Evan Davis",
                "password": "password123",
            },
        ]

        users = {}
        for user_data in users_data:
            user = User(
                email=user_data["email"],
                full_name=user_data["full_name"],
                hashed_password=get_password_hash(user_data["password"]),
                is_active=True,
            )
            session.add(user)
            users[user_data["email"]] = user

        await session.commit()
        print(f"✅ Created {len(users)} users\n")

        # Refresh users to get their IDs
        for email in users:
            await session.refresh(users[email])

        # ==========================================
        # Create Test Organizations
        # ==========================================
        print("🏢 Creating test organizations...")

        orgs_data = [
            {
                "name": "TechCorp",
                "description": "A leading technology company",
                "creator_email": "alice@example.com",
            },
            {
                "name": "DesignStudio",
                "description": "Creative design agency",
                "creator_email": "bob@example.com",
            },
            {
                "name": "DataSystems",
                "description": "Data analytics and systems company",
                "creator_email": "charlie@example.com",
            },
        ]

        orgs = {}
        for org_data in orgs_data:
            org = Org(
                name=org_data["name"],
                description=org_data["description"],
                created_by=users[org_data["creator_email"]].id,
            )
            session.add(org)
            orgs[org_data["name"]] = org

        await session.commit()
        print(f"✅ Created {len(orgs)} organizations\n")

        # Refresh orgs to get their IDs
        for name in orgs:
            await session.refresh(orgs[name])

        # ==========================================
        # Add Members to Organizations
        # ==========================================
        print("👥 Adding members to organizations with roles...\n")

        # TechCorp members
        tech_corp_members = [
            (users["bob@example.com"], "owner"),
            (users["charlie@example.com"], "member"),
            (users["diana@example.com"], "viewer"),
        ]

        for user, role in tech_corp_members:
            stmt = org_members.insert().values(
                org_id=orgs["TechCorp"].id, user_id=user.id, role=role
            )
            await session.execute(stmt)
        print(f"  • TechCorp: Added {len(tech_corp_members)} members")

        # DesignStudio members
        design_studio_members = [
            (users["alice@example.com"], "member"),
            (users["charlie@example.com"], "owner"),
            (users["evan@example.com"], "member"),
        ]

        for user, role in design_studio_members:
            stmt = org_members.insert().values(
                org_id=orgs["DesignStudio"].id, user_id=user.id, role=role
            )
            await session.execute(stmt)
        print(f"  • DesignStudio: Added {len(design_studio_members)} members")

        # DataSystems members
        data_systems_members = [
            (users["alice@example.com"], "viewer"),
            (users["bob@example.com"], "member"),
            (users["diana@example.com"], "owner"),
        ]

        for user, role in data_systems_members:
            stmt = org_members.insert().values(
                org_id=orgs["DataSystems"].id, user_id=user.id, role=role
            )
            await session.execute(stmt)
        print(f"  • DataSystems: Added {len(data_systems_members)} members\n")

        await session.commit()

        # ==========================================
        # Create Test Projects
        # ==========================================
        print("📊 Creating test projects...\n")

        projects_data = [
            # TechCorp projects
            {
                "name": "Mobile App Redesign",
                "description": "Redesigning the mobile app UI/UX",
                "org_name": "TechCorp",
            },
            {
                "name": "Backend API Migration",
                "description": "Migrating from REST to GraphQL",
                "org_name": "TechCorp",
            },
            # DesignStudio projects
            {
                "name": "Brand Identity",
                "description": "Creating new brand guidelines",
                "org_name": "DesignStudio",
            },
            {
                "name": "Website Redesign",
                "description": "Redesigning company website",
                "org_name": "DesignStudio",
            },
            # DataSystems projects
            {
                "name": "Data Pipeline",
                "description": "ETL data pipeline construction",
                "org_name": "DataSystems",
            },
            {
                "name": "Analytics Dashboard",
                "description": "Building real-time analytics dashboard",
                "org_name": "DataSystems",
            },
        ]

        projects = []
        for project_data in projects_data:
            project = Project(
                name=project_data["name"],
                description=project_data["description"],
                org_id=orgs[project_data["org_name"]].id,
            )
            session.add(project)
            projects.append(project)

        await session.commit()
        print(f"✅ Created {len(projects)} projects\n")

        # ==========================================
        # Print Summary
        # ==========================================
        print("=" * 60)
        print("✨ Database seeding completed successfully!")
        print("=" * 60)
        print("\n📋 Summary:")
        print(f"  • Users: {len(users_data)}")
        print(f"  • Organizations: {len(orgs_data)}")
        print(f"  • Projects: {len(projects_data)}")
        print("\n🔐 Test Credentials:")
        for user_data in users_data:
            print(f"  • {user_data['email']} / {user_data['password']}")

        print("\n📋 Organization Details:")
        for org_name, org_data in zip(orgs.keys(), orgs_data):
            print(f"\n  {org_name}:")
            print(f"    Creator: {org_data['creator_email']}")
            print(f"    Members:")
            # Get members for this org
            if org_name == "TechCorp":
                members = tech_corp_members
            elif org_name == "DesignStudio":
                members = design_studio_members
            else:
                members = data_systems_members

            for user, role in members:
                print(f"      • {user.email} ({role})")


async def main():
    try:
        await seed_database()
    except Exception as e:
        print(f"❌ Error during seeding: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
