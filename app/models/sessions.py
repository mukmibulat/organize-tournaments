from datetime import datetime

from sqlalchemy import Integer, ForeignKey, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.users import Users


class Sessions(Base):
    __tablename__ = 'sessions'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(String(100), unique=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id', ondelete = 'CASCADE' ))
    user: Mapped[Users] = relationship()
    expires_at: Mapped[datetime] = mapped_column(DateTime)

