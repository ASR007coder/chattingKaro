
from sqlalchemy import inspect

from backend.app.database.models.report import Report
from backend.app.database.models.user_session import UserSession
from backend.app.database.models.chat_room import ChatRoom
from backend.app.database.models.admin_user import AdminUser


def test_report_table_name():
    assert Report.__tablename__ == "reports"


def test_report_columns():
    expected_columns = {
        "id",
        "reporter_session_id",
        "reported_session_id",
        "chat_room_id",
        "reason",
        "details",
        "status",
        "reviewed_by_admin_id",
        "resolution_note",
        "created_at",
        "reviewed_at",
    }

    actual_columns = set(Report.__table__.columns.keys())

    assert expected_columns == actual_columns


def test_report_primary_key():
    primary_key = Report.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_report_foreign_keys():
    table = Report.__table__

    expected_foreign_keys = {
        "reporter_session_id": "user_sessions.id",
        "reported_session_id": "user_sessions.id",
        "chat_room_id": "chat_rooms.id",
        "reviewed_by_admin_id": "admin_users.id",
    }

    for column_name, target in expected_foreign_keys.items():
        column = table.c[column_name]

        assert any(
            fk.target_fullname == target
            for fk in column.foreign_keys
        )


def test_report_nullable_columns():
    table = Report.__table__

    assert table.c.details.nullable is True
    assert table.c.reviewed_by_admin_id.nullable is True
    assert table.c.resolution_note.nullable is True
    assert table.c.reviewed_at.nullable is True

    assert table.c.reporter_session_id.nullable is False
    assert table.c.reported_session_id.nullable is False
    assert table.c.chat_room_id.nullable is False
    assert table.c.reason.nullable is False
    assert table.c.status.nullable is False


def test_report_default_status():
    status_column = Report.__table__.c.status

    assert status_column.default.arg == "pending"


def test_report_relationships():
    relationships = inspect(Report).relationships

    assert relationships["reporter"].mapper.class_ is UserSession
    assert relationships["reported_session"].mapper.class_ is UserSession
    assert relationships["chat_room"].mapper.class_ is ChatRoom
    assert relationships["reviewed_by_admin"].mapper.class_ is AdminUser


def test_report_relationship_foreign_keys():
    relationships = inspect(Report).relationships

    reporter_fk = relationships["reporter"].local_columns
    reported_fk = relationships["reported_session"].local_columns
    admin_fk = relationships["reviewed_by_admin"].local_columns

    assert Report.__table__.c.reporter_session_id in reporter_fk
    assert Report.__table__.c.reported_session_id in reported_fk
    assert Report.__table__.c.reviewed_by_admin_id in admin_fk


def test_report_check_constraints():
    constraints = {
        constraint.name: str(constraint.sqltext)
        for constraint in Report.__table__.constraints
        if constraint.name
    }

    assert "check_report_status" in constraints
    assert "check_report_different_users" in constraints


def test_report_table_creation(test_engine):
    inspector = inspect(test_engine)

    assert inspector.has_table("reports")
