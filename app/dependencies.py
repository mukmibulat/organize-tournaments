from fastapi import Depends

from app.auth import get_current_user
from app.exceptions import AccessDeniedError
from app.models.users import Users


def require_organizer(user:Users = Depends(get_current_user)):
    if user.role != 'organizer':
        raise AccessDeniedError
    return user

def require_captain_or_organizer(user:Users = Depends(get_current_user)):
    if user.role not in ('organizer', 'captain'):
        raise AccessDeniedError
    return user
        