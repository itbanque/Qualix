from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from passlib.context import CryptContext

from app import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


async def get_user_by_email(db: AsyncSession, email: str) -> models.User | None:
    q = select(models.User).where(models.User.email == email)
    result = await db.execute(q)
    return result.scalars().first()


async def get_user(db: AsyncSession, user_id: int) -> models.User | None:
    q = select(models.User).where(models.User.id == user_id)
    result = await db.execute(q)
    return result.scalars().first()


async def get_user_by_public_id(db: AsyncSession, public_id: str) -> models.User | None:
    q = select(models.User).where(models.User.public_id == public_id)
    result = await db.execute(q)
    return result.scalars().first()


async def create_user(db: AsyncSession, user_create: schemas.UserCreate) -> models.User:
    hashed_password = get_password_hash(user_create.password)
    user = models.User(
        email=user_create.email,
        full_name=user_create.full_name,
        hashed_password=hashed_password,
        is_active=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def create_user_oauth(db: AsyncSession, email: str, full_name: str | None, provider: str, sub: str) -> models.User:
    user = models.User(
        email=email,
        full_name=full_name,
        oauth_provider=provider,
        oauth_sub=sub,
        is_active=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


class CRUDUser:
    async def get(self, db: AsyncSession, *, id: int) -> models.User | None:
        return await get_user(db, user_id=id)

    async def get_by_public_id(self, db: AsyncSession, *, public_id: str) -> models.User | None:
        return await get_user_by_public_id(db, public_id=public_id)

    async def get_by_email(self, db: AsyncSession, *, email: str) -> models.User | None:
        return await get_user_by_email(db, email=email)


crud_user = CRUDUser()
