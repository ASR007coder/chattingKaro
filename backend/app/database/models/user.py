from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base
from typing import TYPE_CHECKING
from backend.app.database.base import Base

if TYPE_CHECKING:
    from backend.app.database.models.admin_user import AdminUser
    from backend.app.database.models.ban import Ban
    from backend.app.database.models.user_session import UserSession
    from backend.app.database.models.user import User
    from backend.app.database.models.report import Report
    from backend.app.database.models.chat_room import ChatRoom


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    is_email_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships

    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user",
    )

    bans: Mapped[list["Ban"]] = relationship(
        back_populates="user",
        foreign_keys="Ban.user_id",
    )