
from sqlalchemy import inspect

from backend.app.database.models import Ban, User, UserSession, AdminUser


def test_ban_table_name():
    assert Ban.__tablename__ == "bans"


def test_ban_columns():
    expected_columns = {
        "id",
        "user_id",
        "session_id",
        "reason",
        "created_by_admin_id",
        "created_at",
        "expires_at",
    }

    actual_columns = set(Ban.__table__.columns.keys())

    assert expected_columns.issubset(actual_columns)


def test_ban_primary_key():
    primary_key = Ban.__table__.primary_key

    assert [column.name for column in primary_key.columns] == ["id"]


def test_ban_target_columns_are_nullable():
    assert Ban.__table__.c.user_id.nullable is True
    assert Ban.__table__.c.session_id.nullable is True


def test_ban_admin_id_is_nullable():
    assert Ban.__table__.c.created_by_admin_id.nullable is True


def test_ban_foreign_keys():
    table = Ban.__table__

    expected_foreign_keys = {
        "user_id": "users.id",
        "session_id": "user_sessions.id",
        "created_by_admin_id": "admin_users.id",
    }

    for column_name, target in expected_foreign_keys.items():
        foreign_keys = table.c[column_name].foreign_keys

        assert any(
            foreign_key.target_fullname == target
            for foreign_key in foreign_keys
        )


def test_ban_relationships():
    relationships = inspect(Ban).relationships

    assert relationships["user"].mapper.class_ is User

    assert relationships["session"].mapper.class_ is UserSession

    assert (
        relationships["created_by_admin"].mapper.class_
        is AdminUser
    )


def test_ban_table_creation(test_engine):
    inspector = inspect(test_engine)

    assert inspector.has_table("bans")
