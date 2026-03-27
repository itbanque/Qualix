from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.org import Org, OrgCreate, OrgInvite, OrgMemberRead, OrgMemberRoleUpdate, OrgUpdate
from app.services.org import org_service

router = APIRouter()


@router.post("/", response_model=Org)
async def create_org(
    org_in: OrgCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new organization for the current user."""
    try:
        org = await org_service.create_org(db, org_in=org_in, current_user=current_user)
        return org
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[Org])
async def get_my_orgs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all organizations the current user can access."""
    return await org_service.get_orgs_for_user(db, user_id=current_user.id)


@router.get("/{org_id}", response_model=Org)
async def get_org(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get an organization by public ID if the current user can access that organization."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_user_in_org = await org_service.is_user_in_org(db, org_id=org.id, user_id=current_user.id)
    if not is_user_in_org:
        raise HTTPException(status_code=403, detail="Not authorized to view this organization")

    return org


@router.get("/{org_id}/members", response_model=List[OrgMemberRead])
async def get_org_members(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get organization members if the current user can access that organization."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_user_in_org = await org_service.is_user_in_org(db, org_id=org.id, user_id=current_user.id)
    if not is_user_in_org:
        raise HTTPException(status_code=403, detail="Not authorized to view this organization")

    members = await org_service.get_org_members_by_public_id(db, org_public_id=org_id)
    return members or []


@router.post("/{org_id}/invite", response_model=Org)
async def invite_org_users(
    org_id: UUID,
    invite: OrgInvite,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Invite existing users into an organization by email if the current user is an owner of that organization."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to invite users")

    try:
        return await org_service.invite_users(db, org=org, members=[m.model_dump() for m in invite.members])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{org_id}/members/{member_id}", response_model=List[OrgMemberRead])
async def update_org_member_role(
    org_id: UUID,
    member_id: UUID,
    member_in: OrgMemberRoleUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an organization member role if the current user is an owner."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to manage members")

    try:
        return await org_service.update_member_role(db, org=org, member_public_id=member_id, role=member_in.role)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{org_id}/members/{member_id}", response_model=List[OrgMemberRead])
async def delete_org_member(
    org_id: UUID,
    member_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove an organization member if the current user is an owner."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to manage members")

    try:
        return await org_service.remove_member(db, org=org, member_public_id=member_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{org_id}", response_model=Org)
async def update_org(
    org_id: UUID,
    org_in: OrgUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an organization if the current user is an owner of that organization."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to update this organization")

    try:
        return await org_service.update_org(db, org=org, org_in=org_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{org_id}")
async def delete_org(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an organization if the current user is an owner of that organization."""
    org = await org_service.get_org_with_projects_by_public_id(db, org_public_id=org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to delete this organization")

    await org_service.delete_org(db, org=org)
    return {"message": "Organization deleted successfully"}
