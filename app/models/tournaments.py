from datetime import date

from sqlalchemy import Integer, String, ForeignKey, Date
from sqlalchemy.orm import mapped_column, Mapped, relationship

from app.database import Base
from app.models.matches import Matches
from app.models.teams import Teams
from app.models.users import Users


class Tournaments(Base):
    __tablename__ = 'tournaments'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    game: Mapped[str] = mapped_column(String)
    start_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String, default='open')
    organizer_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    organizer: Mapped[Users] = relationship()

    teams: Mapped[list[Teams]] = relationship(cascade='all, delete-orphan', passive_deletes=True)
    matches: Mapped[list[Matches]] = relationship(cascade='all, delete-orphan', passive_deletes=True)