from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.org import Org
from app.models.org_member import org_members
from app.models.project import Project
from app.schemas.org import OrgCreate, OrgRole, OrgUpdate


class CRUDOrg(CRUDBase[Org, OrgCreate, OrgUpdate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Org | None:
        result = await db.execute(select(Org).where(Org.name == name))
        return result.scalars().first()

    async def get_by_public_id(self, db: AsyncSession, *, public_id: str) -> Org | None:
        result = await db.execute(
            select(Org).where(Org.public_id == public_id).options(selectinload(Org.creator))
        )
        return result.scalars().first()

    async def get_orgs_by_creator(self, db: AsyncSession, *, creator_id: int) -> list[Org]:
        result = await db.execute(
            select(Org)
            .where(Org.created_by == creator_id)
            .options(
                selectinload(Org.creator),
                selectinload(Org.projects).selectinload(Project.org),
            )
        )
        return result.scalars().all()

    async def get_orgs_for_user(self, db: AsyncSession, *, user_id: int) -> list[Org]:
        result = await db.execute(
            select(Org)
            .outerjoin(org_members, Org.id == org_members.c.org_id)
            .where((Org.created_by == user_id) | (org_members.c.user_id == user_id))
            .options(
                selectinload(Org.creator),
                selectinload(Org.projects).selectinload(Project.org),
            )
            .distinct()
        )
        return result.scalars().all()

    async def get_org_with_projects(self, db: AsyncSession, *, org_id: int) -> Org | None:
        result = await db.execute(
            select(Org)
            .where(Org.id == org_id)
            .options(
                selectinload(Org.creator),
                selectinload(Org.members),
                selectinload(Org.projects).selectinload(Project.org),
            )
        )
        return result.scalars().first()

    async def get_org_with_projects_by_public_id(self, db: AsyncSession, *, public_id: str) -> Org | None:
        result = await db.execute(
            select(Org)
            .where(Org.public_id == public_id)
            .options(
                selectinload(Org.creator),
                selectinload(Org.members),
                selectinload(Org.projects).selectinload(Project.org),
            )
        )
        return result.scalars().first()

    async def get_user_role(self, db: AsyncSession, *, org_id: int, user_id: int) -> str | None:
        result = await db.execute(
            select(org_members.c.role).where(
                org_members.c.org_id == org_id,
                org_members.c.user_id == user_id,
            )
        )
        role = result.scalar_one_or_none()
        return str(role) if role is not None else None

    async def get_member_roles(self, db: AsyncSession, *, org_id: int) -> dict[int, str]:
        result = await db.execute(
            select(org_members.c.user_id, org_members.c.role).where(org_members.c.org_id == org_id)
        )
        return {user_id: str(role) for user_id, role in result.all()}

    async def create_org(self, db: AsyncSession, *, obj_in: OrgCreate, creator_id: int) -> Org:
        org_data = obj_in.model_dump(exclude_unset=True)
        org = Org(**org_data, created_by=creator_id)
        db.add(org)
        await db.flush()
        await db.commit()
        return await self.get_org_with_projects(db, org_id=org.id)

    async def add_members(self, db: AsyncSession, *, org: Org, members: list[dict]) -> Org:
        exist_member_ids = {user.id for user in org.members}
        for member in members:
            user_id = member["user_id"]
            role = member.get("role", OrgRole.MEMBER)
            if user_id in exist_member_ids:
                continue
            if role not in {OrgRole.OWNER, OrgRole.MEMBER, OrgRole.VIEWER, "owner", "member", "viewer"}:
                raise ValueError("Invalid role; must be one of owner, member, viewer")
            await db.execute(
                org_members.insert().values(org_id=org.id, user_id=user_id, role=str(role))
            )
        await db.commit()
        return await self.get_org_with_projects(db, org_id=org.id)

    async def update_member_role(self, db: AsyncSession, *, org_id: int, user_id: int, role: OrgRole | str) -> None:
        await db.execute(
            org_members.update()
            .where(org_members.c.org_id == org_id, org_members.c.user_id == user_id)
            .values(role=str(role))
        )
        await db.commit()

    async def remove_member(self, db: AsyncSession, *, org_id: int, user_id: int) -> None:
        await db.execute(
            org_members.delete().where(org_members.c.org_id == org_id, org_members.c.user_id == user_id)
        )
        await db.commit()


crud_org = CRUDOrg(Org)
