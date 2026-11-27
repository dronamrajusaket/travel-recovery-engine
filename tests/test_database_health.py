
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_database_health_endpoint():
    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json() == {"database": "connected"}
