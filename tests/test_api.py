from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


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