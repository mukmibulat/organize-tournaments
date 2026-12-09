from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_team_by_id
from app.dependencies import require_organizer
from app.exceptions import NotFoundError
from app.models.users import Users

router = APIRouter()

@router.post('/api/teams/{team_id}/approve')
def approve_team(
        team_id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_organizer),
):
    team = get_team_by_id(db, team_id)
    if team is None:
        raise NotFoundError()

    team.is_approved = True
    db.commit()

    return {'status': 'approved'}