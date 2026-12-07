from fastapi import Depends, APIRouter
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import HTMLResponse

from app.auth import get_current_user
from app.database import get_db
from app.models.tournaments import Tournaments
from app.models.users import Users
from app.templates import templates

router = APIRouter()

@router.get('/tournaments', response_class=HTMLResponse)
def tournaments_info(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(get_current_user),
):
    tournaments = db.scalars(select(Tournaments).order_by(Tournaments.start_date)).all()
    return templates.TemplateResponse(
        request=request,
        name = 'tournaments.html',
        context={'tournaments': tournaments, 'user': user}
    )
