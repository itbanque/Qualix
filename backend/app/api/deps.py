from app.db import get_db
from app.services.auth import AuthService

get_current_user = AuthService.get_current_user
get_current_active_user = AuthService.get_current_active_user

__all__ = ["get_db", "get_current_user", "get_current_active_user"]
