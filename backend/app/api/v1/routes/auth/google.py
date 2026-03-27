from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.auth import AuthService
from app.services.auth.google_oauth import get_oauth_provider
from app.services.user import UserService
from app.core.config import settings
from app.db import get_db

router = APIRouter(prefix="/google", tags=["auth-google"])


@router.get("/login")
async def google_login(request: Request):
    provider_client = get_oauth_provider("google")
    redirect_uri = settings.OAUTH_REDIRECT_URI
    return await provider_client.authorize_redirect(request, redirect_uri)


@router.get("/callback")
async def google_callback(request: Request, db: AsyncSession = Depends(get_db)):
    provider_client = get_oauth_provider("google")
    token = await provider_client.authorize_access_token(request)
    user_info = await provider_client.parse_id_token(request, token)

    if not user_info or not user_info.get("email"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Google auth failed")

    email = user_info["email"]
    full_name = user_info.get("name")
    sub = user_info.get("sub")

    user = await UserService.get_by_email(db, email=email)
    if not user:
        user = await UserService.create_oauth(db, email=email, full_name=full_name, provider="google", sub=sub)

    access_token = AuthService.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}
