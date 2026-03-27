from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class CRUDProject(CRUDBase[Project, ProjectCreate, ProjectUpdate]):
    async def create_with_org_id(
        self,
        db: AsyncSession,
        *,
        name: str,
        description: str | None,
        org_id: int,
    ) -> Project:
        project = Project(name=name, description=description, org_id=org_id)
        db.add(project)
        await db.commit()
        return await self.get_by_public_id(db, public_id=project.public_id)

    async def get_by_public_id(self, db: AsyncSession, *, public_id: str) -> Project | None:
        result = await db.execute(
            select(Project).where(Project.public_id == public_id).options(selectinload(Project.org))
        )
        return result.scalars().first()

    async def get_projects_by_org(self, db: AsyncSession, *, org_id: int) -> list[Project]:
        result = await db.execute(
            select(Project).where(Project.org_id == org_id).options(selectinload(Project.org))
        )
        return result.scalars().all()

    async def get_by_name_and_org(self, db: AsyncSession, *, name: str, org_id: int) -> Project | None:
        result = await db.execute(
            select(Project)
            .where(Project.name == name, Project.org_id == org_id)
            .options(selectinload(Project.org))
        )
        return result.scalars().first()


crud_project = CRUDProject(Project)
