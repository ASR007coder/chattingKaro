
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import configure_mappers

from backend.app.database.base import Base
from backend.app.database import models


@pytest.fixture
def test_engine():
    engine = create_engine("sqlite:///:memory:")

    # Ensure all model relationships are configured.
    configure_mappers()

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
