from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base

if TYPE_CHECKING:
    from backend.app.database.models.admin_user import AdminUser
    from backend.app.database.models.ban import Ban
    from backend.app.database.models.user_session import UserSession
    from backend.app.database.models.user import User
class Ban(Base):
    __tablename__ = "bans"

    __table_args__ = (
        CheckConstraint(
            "session_id IS NOT NULL OR user_id IS NOT NULL",
            name="check_ban_has_target",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    session_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("user_sessions.id"),
        nullable=True,
        index=True,
    )

    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    created_by_admin_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("admin_users.id"),
        nullable=True,
    )

    reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships

    session: Mapped["UserSession | None"] = relationship(
        back_populates="bans",
        foreign_keys=[session_id],
    )

    user: Mapped["User | None"] = relationship(
        back_populates="bans",
        foreign_keys=[user_id],
    )

    created_by_admin: Mapped["AdminUser | None"] = relationship(
        back_populates="issued_bans",
        foreign_keys=[created_by_admin_id],
    )