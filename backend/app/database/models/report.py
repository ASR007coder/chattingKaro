from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from backend.app.database.base import Base

if TYPE_CHECKING:
    from backend.app.database.models.admin_user import AdminUser
    from backend.app.database.models.ban import Ban
    from backend.app.database.models.user_session import UserSession
    from backend.app.database.models.user import User
    from backend.app.database.models.report import Report
    from backend.app.database.models.chat_room import ChatRoom

class Report(Base):
    __tablename__ = "reports"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'reviewed', 'dismissed', 'action_taken')",
            name="check_report_status",
        ),
        CheckConstraint(
            "reporter_session_id != reported_session_id",
            name="check_report_different_users",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    reporter_session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("user_sessions.id"),
        nullable=False,
        index=True,
    )

    reported_session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("user_sessions.id"),
        nullable=False,
        index=True,
    )

    chat_room_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("chat_rooms.id"),
        nullable=False,
        index=True,
    )

    reason: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
    )

    reviewed_by_admin_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("admin_users.id"),
        nullable=True,
    )

    resolution_note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships

    reporter: Mapped["UserSession"] = relationship(
        back_populates="reports_submitted",
        foreign_keys=[reporter_session_id],
    )

    reported_session: Mapped["UserSession"] = relationship(
        back_populates="reports_received",
        foreign_keys=[reported_session_id],
    )

    chat_room: Mapped["ChatRoom"] = relationship(
        back_populates="reports",
    )

    reviewed_by_admin: Mapped["AdminUser | None"] = relationship(
        back_populates="reviewed_reports",
        foreign_keys=[reviewed_by_admin_id],
    )