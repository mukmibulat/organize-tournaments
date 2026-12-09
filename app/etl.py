import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import BASE_DIR
from app.models.etl_run import EtlRun
from app.models.teams import Teams

DATA_DIR = BASE_DIR / "app" / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_CSV = DATA_DIR / "sample" / "teams_upload.csv"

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

def create_run(db: Session, mode: str, path: str, user_id: int):
    run = EtlRun(mode=mode, source_filename = path, started_by_id = user_id)
    db.add(run)
    db.commit()
    return run

def finish_run(db: Session, run: EtlRun, extracted: int, rejected: int):
    run.finished_at = datetime.now()
    run.status = 'finished'
    run.rows_rejected = rejected
    run.rows_extracted = extracted
    db.commit()

def fail_run(db: Session, run: EtlRun, error: Exception):
    db.rollback()
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()

def run_etl(db: Session, path: Path, tournament_id: int, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = extract_csv(path)
        clean, rejected = transform_dataframe(
            pd.DataFrame(
                rows,
                columns=["name", "tag"],
            )
        )
        load_teams(db, clean, tournament_id, user_id)
        finish_run(db, run, len(rows), len(rejected))
    except Exception as e:
        fail_run(db, run, e)

    return run

def list_sources():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())
    return sources

def resolve_source(name: str):
    if name:
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists():
            return candidate
    return SAMPLE_CSV
