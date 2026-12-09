import csv
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.teams import Teams


def extract_csv(path: Path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def transform_dataframe(raw: pd.DataFrame):
    df = raw.copy()

    df["name"] = df["name"].fillna("").astype(str).str.strip()
    df["tag"] = df["tag"].fillna("").astype(str).str.strip()

    valid = (df["name"].str.len().between(1,50)) & (df["tag"].str.len().between(2, 5))

    rejected = df[~valid]
    ok = df[valid]

    clean = ok.groupby("name", as_index=False, sort=False).first()

    return clean, rejected

def load_teams(db: Session, teams: pd.DataFrame, tournament_id: int, user_id: int):
    team_name = db.scalars(select(Teams.name).where(Teams.tournament_id == tournament_id)).all()
    exists_team = set(team_name)

    new = teams[~teams["name"].isin(exists_team)]

    db.add_all(
        [
            Teams(
                name=row.name,
                tag=row.tag,
                tournament_id=tournament_id,
                captain_id = user_id,
            )
            for row in new.itertuples(index=False)
        ]
    )
    db.commit()
    return len(new)