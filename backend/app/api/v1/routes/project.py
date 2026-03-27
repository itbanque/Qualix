from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.crud.project import crud_project
from app.models.user import User
from app.schemas.project import Project, ProjectCreate, ProjectUpdate
from app.services.org import org_service
from app.services.project import project_service

router = APIRouter()


@router.post("/", response_model=Project)
async def create_project(
    project_in: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new project in an organization (owner-only)."""
    org = await org_service.get_org_by_public_id(db, org_public_id=project_in.org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    is_owner = await org_service.is_user_owner(db, org_id=org.id, user_id=current_user.id)
    if not is_owner:
        raise HTTPException(status_code=403, detail="Not authorized to create projects in this organization")

    try:
        return await project_service.create_project(db, project_in=project_in, org=org)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    
@router.get("/{project_id}", response_model=Project)
async def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a project by public ID if the current user belongs to the project organization."""
    project = await crud_project.get_by_public_id(db, public_id=str(project_id))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Allow any user who belongs to the project organization.
    is_user_in_org = await org_service.is_user_in_org(db, org_id=project.org_id, user_id=current_user.id)
    if not is_user_in_org:
        raise HTTPException(status_code=403, detail="Not authorized to view this project")

    return project


@router.put("/{project_id}", response_model=Project)
async def update_project(
    project_id: UUID,
    project_in: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a project if the current user belongs to the project organization."""
    project = await crud_project.get_by_public_id(db, public_id=str(project_id))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Allow any user who belongs to the project organization.
    is_user_in_org = await org_service.is_user_in_org(db, org_id=project.org_id, user_id=current_user.id)
    if not is_user_in_org:
        raise HTTPException(status_code=403, detail="Not authorized to update this project")

    try:
        return await project_service.update_project(db, project=project, project_in=project_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{project_id}")
async def delete_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a project if the current user belongs to the project organization."""
    project = await crud_project.get_by_public_id(db, public_id=str(project_id))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Allow any user who belongs to the project organization.
    is_user_in_org = await org_service.is_user_in_org(db, org_id=project.org_id, user_id=current_user.id)
    if not is_user_in_org:
        raise HTTPException(status_code=403, detail="Not authorized to delete this project")

    await project_service.delete_project(db, project=project)
    return {"message": "Project deleted successfully"}
