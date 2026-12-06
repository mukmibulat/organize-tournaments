import hashlib
import secrets
from datetime import timedelta, datetime

from fastapi.params import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.database import get_db
from app.exceptions import AuthRequiredError
from app.models.users import Users
from app.models.sessions import Sessions

SESSION_LIFETIME = timedelta(hours=2)

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str):
    return hash_password(password) == password_hash

def create_session(db: Session, user: Users):
    session_id = secrets.token_hex(16)
    expires_at = datetime.now() + SESSION_LIFETIME
    db.add(Sessions(session_id=session_id, user_id = user.id, expires_at = expires_at))
    db.commit()
    return session_id

def get_current_user(
        request: Request,
        db: Session = Depends(get_db),
):
    session_id = request.cookies.get('session_id')
    if not session_id:
        raise AuthRequiredError
    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    if not session:
        raise AuthRequiredError
    if session.expires_at <= datetime.now():
        raise AuthRequiredError
    return session.user

def delete_session(db: Session, session_id: str):
    session = db.scalar(select(Sessions).where(Sessions.session_id==session_id))
    if session is not None:
        db.delete(session)
        db.commit()