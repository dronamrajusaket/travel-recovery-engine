
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.database import get_db
from backend.main import app
from backend.models import RecoveryAttempt


client = TestClient(app)


@pytest.fixture
def test_client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)


# Existing API tests

def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Travel Recovery Engine API is running"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_hotel_room_types():
    response = client.get(
        "/hotels/e3e67a28-e246-46db-8f53-3b2c3677a81e/room-types"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["hotel"] == "Amsterdam Central Hotel"
    assert len(data["room_types"]) == 2
    assert data["room_types"][0]["name"] == "Standard Double"
    assert data["room_types"][1]["name"] == "Family Room"


def test_get_room_types_for_nonexistent_hotel():
    response = client.get(
        "/hotels/00000000-0000-0000-0000-000000000000/room-types"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Hotel not found"


# Recovery API tests

def test_create_recovery_attempt(test_client, recovery_data):
    data = recovery_data(
        disruption_scope="FULL_BOOKING",
        allow_split=False,
    )

    response = test_client.post(
        f"/disruptions/{data['disruption'].id}/recovery-attempts"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["message"] == "Recovery attempt created successfully"
    assert result["recovery_scope"] == "ENTIRE_BOOKING"
    assert result["status"] == "PENDING"
    assert len(result["target_room_ids"]) == 2


def test_create_recovery_attempt_for_missing_disruption(test_client):
    response = test_client.post(
        f"/disruptions/{uuid4()}/recovery-attempts"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Disruption not found"


def test_create_recovery_attempt_with_existing_active_attempt(
    test_client, db_session, recovery_data
):
    data = recovery_data()

    existing_attempt = RecoveryAttempt(
        disruption_id=data["disruption"].id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )

    db_session.add(existing_attempt)
    db_session.commit()

    response = test_client.post(
        f"/disruptions/{data['disruption'].id}/recovery-attempts"
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "An active recovery attempt already exists"
    )
