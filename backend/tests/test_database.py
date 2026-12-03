
from sqlalchemy import text

from backend.app.database.connection import engine, get_db


def test_database_connection():
    """Check that SQLAlchemy can connect to SQLite."""

    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        assert result.scalar() == 1


def test_get_db_provides_session():
    """Check that get_db provides a working database session."""

    db_generator = get_db()
    db = next(db_generator)

    try:
        result = db.execute(text("SELECT 1"))

        assert result.scalar() == 1

    finally:
        db_generator.close()


def test_get_db_closes_session(monkeypatch):
    """Check that get_db closes its session during cleanup."""

    class FakeSession:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()

    monkeypatch.setattr(
        "backend.app.database.connection.SessionLocal",
        lambda: fake_session
    )

    db_generator = get_db()

    next(db_generator)

    assert fake_session.closed is False

    db_generator.close()

    assert fake_session.closed is True
