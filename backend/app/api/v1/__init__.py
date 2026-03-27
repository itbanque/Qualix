from fastapi import APIRouter

from app.api.v1.routes.user import router as user_router
from app.api.v1.routes.org import router as org_router
from app.api.v1.routes.project import router as project_router

api_router = APIRouter(prefix="/v1")
api_router.include_router(user_router)
api_router.include_router(org_router, prefix="/orgs", tags=["orgs"])
api_router.include_router(project_router, prefix="/projects", tags=["projects"])

__all__ = ["api_router"]
