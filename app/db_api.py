from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tournaments import Tournaments


def get_tournament_by_id(db: Session, tournament_id: int):
    return db.scalar(select(Tournaments).where(Tournaments.id == tournament_id))
