from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.teams import Teams
from app.models.tournaments import Tournaments


def get_tournament_by_id(db: Session, tournament_id: int):
    return db.scalar(select(Tournaments).where(Tournaments.id == tournament_id))

def update_tournament_by_id(db: Session, tournament_id: int, tournament_data: dict):
    tournament = get_tournament_by_id(db, tournament_id)
    for key, value in tournament_data.items():
        setattr(tournament, key, value)
    db.commit()

def get_team_by_name(db: Session, tournament_id: int, name: str):
    return db.scalar(select(Teams).where(Teams.tournament_id == tournament_id, Teams.name == name))

def get_team_by_id(db: Session, team_id: int):
    return db.scalar(select(Teams).where(Teams.id == team_id))

