
from sqlalchemy import inspect

from backend.app.database.models import User, UserSession


def test_user_table_name():
    assert User.__tablename__ == "users"


def test_user_columns():
    expected_columns = {
        "id",
        "email",
        "password_hash",
        "is_active",
        "created_at",
        "updated_at",
    }

    actual_columns = set(User.__table__.columns.keys())

    assert expected_columns.issubset(actual_columns)


def test_user_primary_key():
    primary_key = User.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_user_email_is_unique():
    assert User.__table__.c.email.unique is True


def test_user_sessions_relationship():
    relationship = inspect(User).relationships["sessions"]

    assert relationship.mapper.class_ is UserSession


def test_user_table_creation(test_engine):
    inspector = inspect(test_engine)

    assert inspector.has_table("users")
