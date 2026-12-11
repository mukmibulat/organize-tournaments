from sqlalchemy import select

from fastapi import APIRouter, Depends, Form
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse

from app.auth import verify_password, create_session, delete_session, hash_password, SESSION_LIFETIME
from app.database import get_db
from app.models.users import Users
from app.templates import templates
from app.validators import validate_registration

router = APIRouter()

@router.get('/login', response_class=HTMLResponse)
def user_login(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name = 'login.html',
        context= {'error': error}
    )

@router.post('/login')
def login(
        db: Session = Depends(get_db),
        username: str = Form(""),
        password: str = Form(""),
):
    username = username.strip()
    user = db.scalar(select(Users).where(Users.username == username))
    if user is None or not verify_password(password, user.password_hash):
        return RedirectResponse('/login?error=wrong', status_code=303)
    token = create_session(db, user)
    response = RedirectResponse('/tournaments', status_code=303)
    response.set_cookie('session_id', token, max_age=int(SESSION_LIFETIME.total_seconds()), httponly=True, samesite="lax")
    return response

@router.post('/logout')
def logout(
        request: Request,
        db: Session = Depends(get_db),
):
    session_id = request.cookies.get('session_id')
    if session_id:
        delete_session(db, session_id)
    response = RedirectResponse('/login', status_code=303)
    response.delete_cookie('session_id')
    return response

@router.get('/register', response_class=HTMLResponse)
def user_register(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name='register.html',
        context={'error': error}
    )

@router.post('/register')
def register(
        db: Session = Depends(get_db),
        username: str = Form(""),
        password: str = Form(""),
        role: str = Form(),
):
    username = username.strip()
    validate = validate_registration(username, password, role)
    if isinstance(validate, str):
        return RedirectResponse(f'/register?error={validate}', status_code=303)
    user = db.scalar(select(Users).where(Users.username == username))
    if user is not None:
        return RedirectResponse('/register?error=Такой логин уже занят', status_code=303)
    password_hash = hash_password(password)
    db.add(Users(username=username, password_hash=password_hash, role=role))
    db.commit()
    return RedirectResponse('/login', status_code=303)





