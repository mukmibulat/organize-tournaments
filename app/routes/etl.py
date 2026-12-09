from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse

from app.database import get_db
from app.db_api import get_tournament_by_id
from app.dependencies import require_organizer
from app.etl import list_sources, UPLOAD_DIR, resolve_source, run_etl
from app.exceptions import NotFoundError
from app.models.etl_run import EtlRun
from app.models.tournaments import Tournaments
from app.models.users import Users
from app.templates import templates

router = APIRouter()

@router.get('/etl', response_class=HTMLResponse)
def show_page(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
        msg: str | None = None,
        error: str | None = None,
        run_id: int | None = None,
):
    runs = db.scalars(select(EtlRun).order_by(EtlRun.id.desc()).limit(20)).all()
    tournaments = db.scalars(select(Tournaments).order_by(Tournaments.start_date)).all()
    return templates.TemplateResponse(
        request=request,
        name = "etl.html",
        context={
            "runs": runs,
            "tournaments": tournaments,
            "sources": list_sources(),
            "msg": msg,
            "error": error,
            "last_run_id": run_id,
            "user": user
        }
    )

@router.post('/etl/upload')
def upload_file(
        file: UploadFile,
        user: Users = Depends(require_organizer),
):
    if not file.filename:
        return RedirectResponse('/etl?error=nofile', status_code=303)
    if not file.filename.lower().endswith(".csv"):
        return RedirectResponse('/etl?error=notcsv', status_code=303)
    payload = file.file.read()
    if len(payload) > (2*1024*1024):
        return RedirectResponse('/etl?error=big', status_code=303)

    safe_name = Path(file.filename).name
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / f"{stamp}_{safe_name}").write_bytes(payload)
    return RedirectResponse('/etl?msg=uploaded', status_code=303)

@router.post('/etl/run')
def etl_run(
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
        source: str = Form("sample"),
        tournament_id: int | None = Form(None),
):
    if tournament_id is None:
        return RedirectResponse('/etl?error=notournament', status_code=303)

    tournament = get_tournament_by_id(db, tournament_id)
    if tournament is None:
        raise NotFoundError()

    run = run_etl(db, resolve_source(source), tournament_id, user.id)
    return RedirectResponse(f'/etl?msg={run.status}&run_id={run.id}', status_code=303)

