from datetime import date
from http.client import responses

from fastapi import Depends, APIRouter, Form
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse

from app.auth import get_current_user
from app.database import get_db
from app.dependencies import require_organizer
from app.exceptions import NotFoundError
from app.models.tournaments import Tournaments
from app.models.users import Users
from app.templates import templates
from app.db_api import get_tournament_by_id, update_tournament_by_id
from app.validators import validate_tournament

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

@router.post('/tournaments/new')
def save_new_tournament(
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
        title: str = Form(),
        game: str = Form(),
        start_date: str = Form(),
        status: str = Form(),
):
    title = title.strip()
    game = game.strip()

    error = validate_tournament(title, game, start_date, status)
    if error:
        return RedirectResponse(f'/tournaments/new?error={error}', status_code=303)
    true_date = date.fromisoformat(start_date)
    db.add(Tournaments(title=title, game=game, start_date=true_date, status=status, organizer_id = user.id))
    db.commit()
    return RedirectResponse('/tournaments', status_code=303)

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

@router.get('/tournaments/{tournament_id}/edit', response_class=HTMLResponse)
def edit_tournament(
    tournament_id: int,
    request: Request,
    error: str | None = None,
    db: Session = Depends(get_db),
    user: Users = Depends(require_organizer),
):
    tournament = get_tournament_by_id(db, tournament_id)
    if tournament is None:
        raise NotFoundError()
    return templates.TemplateResponse(
        request=request,
        name = 'tournament_edit.html',
        context={'tournament': tournament, 'error': error, 'user': user}
    )

@router.post('/tournaments/{tournament_id}/edit')
def save_edit_tournament(
        tournament_id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
        title: str = Form(),
        game: str = Form(),
        start_date: str = Form(),
        status: str = Form(),
):
    tournament = get_tournament_by_id(db, tournament_id)
    if tournament is None:
        raise NotFoundError()
    title = title.strip()
    game = game.strip()

    error = validate_tournament(title, game, start_date, status)
    if error:
        return RedirectResponse(f'/tournaments/{tournament_id}/edit?error={error}', status_code=303)

    true_date = date.fromisoformat(start_date)
    tournament_data = {
        'title': title,
        'game': game,
        'start_date': true_date,
        'status': status
    }
    update_tournament_by_id(db, tournament_id, tournament_data)

    return RedirectResponse(f'/tournaments/{tournament_id}', status_code=303)

@router.post('/tournaments/{tournament_id}/delete')
def delete_tournament(
        tournament_id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
):
    tournament = get_tournament_by_id(db, tournament_id)
    if tournament is None:
        raise NotFoundError()
    db.delete(tournament)
    db.commit()
    return RedirectResponse('/tournaments', status_code=303)