from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, relationship, mapped_column

from app.database import Base
from app.models.teams import Teams


class Matches(Base):
    __tablename__ = 'matches'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tournament_id: Mapped[int] = mapped_column(Integer, ForeignKey('tournaments.id', ondelete = 'CASCADE'))
    team1_id: Mapped[int] = mapped_column(Integer, ForeignKey('teams.id', ondelete='CASCADE'))
    team2_id: Mapped[int] = mapped_column(Integer, ForeignKey('teams.id', ondelete='CASCADE'))
    score1: Mapped[int] = mapped_column(Integer, default=0)
    score2: Mapped[int] = mapped_column(Integer, default=0)

    team1: Mapped[Teams] = relationship(foreign_keys=[team1_id])
    team2: Mapped[Teams] = relationship(foreign_keys=[team2_id])