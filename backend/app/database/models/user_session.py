from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.base import Base
if TYPE_CHECKING:
    from backend.app.database.models.admin_user import AdminUser
    from backend.app.database.models.ban import Ban
    from backend.app.database.models.user_session import UserSession
    from backend.app.database.models.user import User
    from backend.app.database.models.report import Report
    from backend.app.database.models.chat_room import ChatRoom


class UserSession(Base):
    __tablename__ = "user_sessions"

    __table_args__ = (
        CheckConstraint(
            "session_type IN ('anonymous', 'registered')",
            name="check_session_type",
        ),
        CheckConstraint(
            "(session_type = 'anonymous' AND user_id IS NULL) OR "
            "(session_type = 'registered' AND user_id IS NOT NULL)",
            name="check_session_identity",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    session_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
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

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships

    user: Mapped["User | None"] = relationship(
        back_populates="sessions",
    )

    rooms_as_participant_1: Mapped[list["ChatRoom"]] = relationship(
        back_populates="participant_1",
        foreign_keys="ChatRoom.participant_1_session_id",
    )

    rooms_as_participant_2: Mapped[list["ChatRoom"]] = relationship(
        back_populates="participant_2",
        foreign_keys="ChatRoom.participant_2_session_id",
    )

    reports_submitted: Mapped[list["Report"]] = relationship(
        back_populates="reporter",
        foreign_keys="Report.reporter_session_id",
    )

    reports_received: Mapped[list["Report"]] = relationship(
        back_populates="reported_session",
        foreign_keys="Report.reported_session_id",
    )

    bans: Mapped[list["Ban"]] = relationship(
        back_populates="session",
        foreign_keys="Ban.session_id",
    )