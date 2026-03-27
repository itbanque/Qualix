from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.org import crud_org
from app.crud.project import crud_project
from app.models.org import Org
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    @staticmethod
    async def create_project(db: AsyncSession, *, project_in: ProjectCreate, org: Org | None = None) -> Project:
        # Verify org exists
        resolved_org = org or await crud_org.get_by_public_id(db, public_id=str(project_in.org_id))
        if not resolved_org:
            raise ValueError("Organization not found")

        # Check if project name already exists in this org
        existing_project = await crud_project.get_by_name_and_org(
            db, name=project_in.name, org_id=resolved_org.id
        )
        if existing_project:
            raise ValueError("Project name already exists in this organization")

        return await crud_project.create_with_org_id(
            db,
            name=project_in.name,
            description=project_in.description,
            org_id=resolved_org.id,
        )

    @staticmethod
    async def get_projects_by_org(db: AsyncSession, *, org_id: int) -> list[Project]:
        return await crud_project.get_projects_by_org(db, org_id=org_id)

    @staticmethod
    async def update_project(db: AsyncSession, *, project: Project, project_in: ProjectUpdate) -> Project:
        # Check if new name conflicts with existing project in same org
        if project_in.name and project_in.name != project.name:
            existing_project = await crud_project.get_by_name_and_org(
                db, name=project_in.name, org_id=project.org_id
            )
            if existing_project:
                raise ValueError("Project name already exists in this organization")
        updated_project = await crud_project.update(db, db_obj=project, obj_in=project_in)
        return await crud_project.get_by_public_id(db, public_id=updated_project.public_id)

    @staticmethod
    async def delete_project(db: AsyncSession, *, project: Project) -> Project:
        return await crud_project.remove(db, id=project.id)


project_service = ProjectService()
