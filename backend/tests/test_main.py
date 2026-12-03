
from fastapi.testclient import TestClient
from unittest.mock import patch

from backend.app.main import app


def test_root_endpoint():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to chattingKaro API"
    }


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["dependencies"]["database"] == "healthy"
    assert data["dependencies"]["redis"] == "not_configured"



def test_health_endpoint_when_database_fails():
    # Start the application normally first.
    with TestClient(app) as client:

        # Simulate database failure only during the request.
        with patch(
            "backend.app.routers.health.engine.connect",
            side_effect=Exception("Database unavailable"),
        ):
            response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "unhealthy"
    assert data["dependencies"]["database"] == "unhealthy"


def test_application_metadata():
    assert app.title == "chattingKaro API"
    assert app.version == "1.0.0"
