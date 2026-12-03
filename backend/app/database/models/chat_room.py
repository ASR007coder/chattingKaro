from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String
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



class ChatRoom(Base):
    __tablename__ = "chat_rooms"

    __table_args__ = (
        CheckConstraint(
            "participant_1_session_id != participant_2_session_id",
            name="check_different_participants",
        ),
        CheckConstraint(
            "status IN ('active', 'ended')",
            name="check_chat_room_status",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    participant_1_session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("user_sessions.id"),
        nullable=False,
        index=True,
    )

    participant_2_session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("user_sessions.id"),
        nullable=False,
        index=True,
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

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships

    participant_1: Mapped["UserSession"] = relationship(
        back_populates="rooms_as_participant_1",
        foreign_keys=[participant_1_session_id],
    )

    participant_2: Mapped["UserSession"] = relationship(
        back_populates="rooms_as_participant_2",
        foreign_keys=[participant_2_session_id],
    )

    reports: Mapped[list["Report"]] = relationship(
        back_populates="chat_room",
    )