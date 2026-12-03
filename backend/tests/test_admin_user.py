
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import configure_mappers

from backend.app.database.base import Base
from backend.app.database.models.admin_user import AdminUser


def test_admin_user_table_name():
    """Check that the model uses the correct table name."""

    assert AdminUser.__tablename__ == "admin_users"


def test_admin_user_columns():
    """Check that all expected columns exist."""

    columns = AdminUser.__table__.columns

    expected_columns = {
        "id",
        "username",
        "email",
        "password_hash",
        "is_active",
        "created_at",
        "updated_at",
    }

    assert expected_columns.issubset(set(columns.keys()))


def test_admin_user_primary_key():
    """Check that id is the primary key."""

    primary_key = AdminUser.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_admin_user_unique_constraints():
    """Check that username and email are unique."""

    assert AdminUser.__table__.c.username.unique is True
    assert AdminUser.__table__.c.email.unique is True


def test_admin_user_database_table_creation():
    """Check whether SQLAlchemy can create the table in SQLite."""

    test_engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(
        bind=test_engine,
        tables=[AdminUser.__table__],
    )

    inspector = inspect(test_engine)

    assert inspector.has_table("admin_users")

    test_engine.dispose()
