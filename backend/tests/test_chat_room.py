
from sqlalchemy import inspect

from backend.app.database.models import ChatRoom, UserSession, Report


def test_chat_room_table_name():
    assert ChatRoom.__tablename__ == "chat_rooms"


def test_chat_room_columns():
    expected_columns = {
        "id",
        "participant_1_session_id",
        "participant_2_session_id",
        "status",
        "created_at",
        "ended_at",
    }

    actual_columns = set(ChatRoom.__table__.columns.keys())

    assert expected_columns.issubset(actual_columns)


def test_chat_room_primary_key():
    primary_key = ChatRoom.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_chat_room_participant_foreign_keys():
    table = ChatRoom.__table__

    assert any(
        fk.target_fullname == "user_sessions.id"
        for fk in table.c.participant_1_session_id.foreign_keys
    )

    assert any(
        fk.target_fullname == "user_sessions.id"
        for fk in table.c.participant_2_session_id.foreign_keys
    )


def test_chat_room_participant_relationships():
    relationships = inspect(ChatRoom).relationships

    assert relationships["participant_1"].mapper.class_ is UserSession

    assert relationships["participant_2"].mapper.class_ is UserSession


def test_chat_room_reports_relationship():
    relationship = inspect(ChatRoom).relationships["reports"]

    assert relationship.mapper.class_ is Report


def test_chat_room_check_constraints():
    constraints = {
        constraint.name: str(constraint.sqltext)
        for constraint in ChatRoom.__table__.constraints
        if constraint.name
    }

    assert "check_different_participants" in constraints
    assert "check_chat_room_status" in constraints


def test_chat_room_table_creation(test_engine):
    inspector = inspect(test_engine)

    assert inspector.has_table("chat_rooms")
