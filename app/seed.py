from datetime import date

from sqlalchemy import select, func

from app.auth import hash_password
from app.database import engine, Base, SessionLocal
from app.models.matches import Matches
from app.models.teams import Teams
from app.models.tournaments import Tournaments
from app.models.users import Users
from app.models.sessions import Sessions
from app.models.etl_run import EtlRun

USERS = [
    ('organizer', hash_password('123456'), 'organizer'),
    ('captain', hash_password('qwerty'), 'captain'),
    ('guest', hash_password('asdfg'), 'guest')
]

DEFAULT_TOURNAMENTS = [
    ('Major', 'Counter-Strike 2', date(2026, 12, 1), 'ongoing'),
    ('Blast', 'Counter-Strike 2', date(2027, 1, 28), 'open')
]

DEFAULT_MATCHES = [
    ('Navi', 12, 11, 'Vitality', 'Major'),
    ('Spirit', 6, 7, 'Falcons', 'Major')
]

DEFAULT_TEAMS = [
    ('Spirit', 'SPRT', True, 'Major'),
    ('Falcons', 'FLCN', True, 'Major'),
    ('Navi', 'NAVI', True, 'Major'),
    ('Vitality', 'VTLT', True, 'Major'),
    ('Mouz', 'MOUZ', False, 'Blast'),
    ('Furia', 'FURIA', False, 'Blast')
]

def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for username, password_hash, role in USERS:
                db.add(Users(username=username, password_hash=password_hash, role=role))
                db.flush()

            tournaments_by_title = {}
            for title, game, start_date, status in DEFAULT_TOURNAMENTS:
                organizer = db.scalar(select(Users).where(Users.username == 'organizer'))
                tournament = Tournaments(title=title, game=game, start_date=start_date, status=status, organizer=organizer)
                db.add(tournament)
                tournaments_by_title[title] = tournament
                db.flush()

            teams_by_name = {}
            for name, tag, is_approved, tournament_title in DEFAULT_TEAMS:
                tournament_id = tournaments_by_title[tournament_title].id
                team = Teams(name=name, tag=tag, is_approved=is_approved, tournament_id=tournament_id)
                db.add(team)
                teams_by_name[name] = team
                db.flush()

            for team1, score1, score2, team2, tournament_title in DEFAULT_MATCHES:
                tournament_id = tournaments_by_title[tournament_title].id
                db.add(Matches(team1=teams_by_name[team1], score1=score1, score2=score2, team2=teams_by_name[team2], tournament_id=tournament_id))
                db.flush()

        db.commit()

if __name__ == '__main__':
    init_db()