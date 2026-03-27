from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.org import crud_org
from app.crud.user import crud_user
from app.models.org import Org
from app.schemas.org import OrgCreate, OrgMemberRead, OrgRole, OrgUpdate


class OrgService:
    @staticmethod
    async def create_org(db: AsyncSession, *, org_in: OrgCreate, current_user) -> Org:
        existing_org = await crud_org.get_by_name(db, name=org_in.name)
        if existing_org:
            raise ValueError("Organization name already exists")

        org = await crud_org.create_org(db, obj_in=org_in, creator_id=current_user.id)
        return org

    @staticmethod
    async def invite_users(db: AsyncSession, *, org: Org, members: List[dict]) -> Org:
        resolved_members: list[dict] = []
        for member in members:
            email = member["email"]
            role = member.get("role", OrgRole.MEMBER)
            user = await crud_user.get_by_email(db, email=email)
            if not user:
                raise ValueError(f"User with email {email} does not exist")
            resolved_members.append({"user_id": user.id, "role": str(role)})

        return await crud_org.add_members(db, org=org, members=resolved_members)

    @staticmethod
    async def update_member_role(
        db: AsyncSession,
        *,
        org: Org,
        member_public_id: UUID | str,
        role: OrgRole,
    ) -> list[OrgMemberRead]:
        member = await crud_user.get_by_public_id(db, public_id=str(member_public_id))
        if not member:
            raise ValueError("Member not found")

        if org.creator is not None and member.id == org.creator.id:
            raise ValueError("Cannot change the workspace creator's role")

        if not any(existing_member.id == member.id for existing_member in org.members):
            raise ValueError("Member not found")

        await crud_org.update_member_role(db, org_id=org.id, user_id=member.id, role=role)
        return await OrgService.get_org_members_by_public_id(db, org_public_id=org.public_id) or []

    @staticmethod
    async def remove_member(
        db: AsyncSession,
        *,
        org: Org,
        member_public_id: UUID | str,
    ) -> list[OrgMemberRead]:
        member = await crud_user.get_by_public_id(db, public_id=str(member_public_id))
        if not member:
            raise ValueError("Member not found")

        if org.creator is not None and member.id == org.creator.id:
            raise ValueError("Cannot remove the workspace creator")

        if not any(existing_member.id == member.id for existing_member in org.members):
            raise ValueError("Member not found")

        await crud_org.remove_member(db, org_id=org.id, user_id=member.id)
        return await OrgService.get_org_members_by_public_id(db, org_public_id=org.public_id) or []

    @staticmethod
    async def get_orgs_for_user(db: AsyncSession, *, user_id: int) -> list[Org]:
        return await crud_org.get_orgs_for_user(db, user_id=user_id)

    @staticmethod
    async def get_org_with_projects(db: AsyncSession, *, org_id: int) -> Org | None:
        return await crud_org.get_org_with_projects(db, org_id=org_id)

    @staticmethod
    async def get_org_by_public_id(db: AsyncSession, *, org_public_id: UUID | str) -> Org | None:
        return await crud_org.get_by_public_id(db, public_id=str(org_public_id))

    @staticmethod
    async def get_org_with_projects_by_public_id(db: AsyncSession, *, org_public_id: UUID | str) -> Org | None:
        return await crud_org.get_org_with_projects_by_public_id(db, public_id=str(org_public_id))

    @staticmethod
    async def get_org_members_by_public_id(db: AsyncSession, *, org_public_id: UUID | str) -> list[OrgMemberRead] | None:
        org = await crud_org.get_org_with_projects_by_public_id(db, public_id=str(org_public_id))
        if not org:
            return None

        member_roles = await crud_org.get_member_roles(db, org_id=org.id)
        members: list[OrgMemberRead] = []

        if org.creator is not None:
            members.append(
                OrgMemberRead(
                    id=UUID(org.creator.public_id),
                    email=org.creator.email,
                    full_name=org.creator.full_name,
                    role=OrgRole.OWNER,
                    is_creator=True,
                )
            )

        for member in org.members:
            if org.creator is not None and member.id == org.creator.id:
                continue

            members.append(
                OrgMemberRead(
                    id=UUID(member.public_id),
                    email=member.email,
                    full_name=member.full_name,
                    role=OrgRole(member_roles.get(member.id, OrgRole.MEMBER)),
                    is_creator=False,
                )
            )

        return members

    @staticmethod
    async def update_org(db: AsyncSession, *, org: Org, org_in: OrgUpdate) -> Org:
        if org_in.name and org_in.name != org.name:
            existing_org = await crud_org.get_by_name(db, name=org_in.name)
            if existing_org:
                raise ValueError("Organization name already exists")

        update_data = org_in.model_dump(exclude_unset=True)
        if update_data:
            org = await crud_org.update(db, db_obj=org, obj_in=update_data)

        return await crud_org.get_org_with_projects(db, org_id=org.id)

    @staticmethod
    async def delete_org(db: AsyncSession, *, org: Org) -> Org:
        return await crud_org.remove(db, id=org.id)

    @staticmethod
    async def is_user_creator(db: AsyncSession, *, org_id: int, user_id: int) -> bool:
        org = await crud_org.get(db, id=org_id)
        if not org:
            return False
        return org.created_by == user_id

    @staticmethod
    async def is_user_owner(db: AsyncSession, *, org_id: int, user_id: int) -> bool:
        org = await crud_org.get(db, id=org_id)
        if not org:
            return False
        if org.created_by == user_id:
            return True
        role = await crud_org.get_user_role(db, org_id=org_id, user_id=user_id)
        return role == OrgRole.OWNER

    @staticmethod
    async def is_user_in_org(db: AsyncSession, *, org_id: int, user_id: int) -> bool:
        org = await crud_org.get_org_with_projects(db, org_id=org_id)
        if not org:
            return False
        if org.created_by == user_id:
            return True
        if any(member.id == user_id for member in org.members):
            return True
        return False


org_service = OrgService()
