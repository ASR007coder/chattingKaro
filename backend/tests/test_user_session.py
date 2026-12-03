
from sqlalchemy import inspect

from backend.app.database.models import UserSession, User


def test_user_session_table_name():
    assert UserSession.__tablename__ == "user_sessions"


def test_user_session_columns():
    expected_columns = {
        "id",
        "user_id",
        "status",
        "created_at",
        "expires_at",
        "ended_at",
    }

    actual_columns = set(UserSession.__table__.columns.keys())

    assert expected_columns.issubset(actual_columns)


def test_user_session_primary_key():
    primary_key = UserSession.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_user_id_is_nullable():
    assert UserSession.__table__.c.user_id.nullable is True


def test_user_session_user_foreign_key():
    foreign_keys = UserSession.__table__.c.user_id.foreign_keys

    assert any(
        foreign_key.target_fullname == "users.id"
        for foreign_key in foreign_keys
    )


def test_user_session_relationship():
    relationship = inspect(UserSession).relationships["user"]

    assert relationship.mapper.class_ is User


def test_user_session_table_creation(test_engine):
    inspector = inspect(test_engine)

    assert inspector.has_table("user_sessions")
