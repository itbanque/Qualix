from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, schemas
from app.models import User


class UserService:
    @staticmethod
    async def get_by_email(db: AsyncSession, email: str) -> User | None:
        return await crud.get_user_by_email(db, email=email)

    @staticmethod
    async def create_local(db: AsyncSession, user_create: schemas.UserCreate) -> User:
        return await crud.create_user(db, user_create)

    @staticmethod
    async def create_oauth(db: AsyncSession, email: str, full_name: str | None, provider: str, sub: str) -> User:
        return await crud.create_user_oauth(db, email=email, full_name=full_name, provider=provider, sub=sub)
