from http.client import responses

from fastapi import Depends, APIRouter
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import HTMLResponse

from app.auth import get_current_user
from app.database import get_db
from app.dependencies import require_organizer
from app.exceptions import NotFoundError
from app.models.tournaments import Tournaments
from app.models.users import Users
from app.templates import templates
from app.db_api import get_tournament_by_id

router = APIRouter()


@router.get('/tournaments/new', response_class=HTMLResponse)
def tournaments_new(
        request: Request,
        error: str | None = None,
        user: Users = Depends(require_organizer),
):
    return templates.TemplateResponse(
        request=request,
        name = 'tournament_new.html',
        context = {'error': error, 'user': user},
    )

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

@router.get('/tournaments/{tournament_id}', response_class=HTMLResponse)
def tournament_info(
        tournament_id: int,
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(get_current_user),
):
    tournament = get_tournament_by_id(db, tournament_id)
    if tournament is None:
        raise NotFoundError()
    return templates.TemplateResponse(
        request=request,
        name = 'tournament.html',
        context= {'tournament': tournament, 'user': user}
    )