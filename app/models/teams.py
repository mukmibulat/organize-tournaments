from typing import Optional

from sqlalchemy import Integer, String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Teams(Base):
    __tablename__ = 'teams'
    __table_args__ = (UniqueConstraint('tournament_id', 'name'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    tag: Mapped[str] = mapped_column(String(5))
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    tournament_id: Mapped[int] = mapped_column(Integer, ForeignKey('tournaments.id', ondelete='CASCADE'))
    captain_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('users.id'), nullable=True)