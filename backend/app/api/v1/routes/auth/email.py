from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import schemas
from app.services.auth import AuthService
from app.services.user import UserService
from app.db import get_db

router = APIRouter(prefix="/email", tags=["auth-email"])


@router.post("/register", response_model=schemas.UserRead)
async def register_user(user_create: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if user already exists
    existing_user = await UserService.get_by_email(db, user_create.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )

    user = await UserService.create_local(db, user_create)
    return user


@router.post("/login", response_model=schemas.Token)
async def login_user(email: str, password: str, db: AsyncSession = Depends(get_db)):
    user = await AuthService.authenticate_user(db, email, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = AuthService.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}
