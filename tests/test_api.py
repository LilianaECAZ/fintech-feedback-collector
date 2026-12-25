import pytest
from src.app import create_app

@pytest.fixture()
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
        "API_KEY": "test-secret",
    })
    return app.test_client()

def test_health(client):
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.json == {"status": "healthy"}

def test_submit_feedback(client):
    response = client.post("/v1/feedback", json={
        "category": "payments", "rating": 5, "message": "Transfer was easy"
    })
    assert response.status_code == 201
    assert response.json["category"] == "payments"
    assert "id" in response.json

def test_reject_invalid_rating(client):
    response = client.post("/v1/feedback", json={
        "category": "cards", "rating": 8, "message": "Card issue"
    })
    assert response.status_code == 400
    assert "error" in response.json

def test_reject_invalid_category(client):
    response = client.post("/v1/feedback", json={
        "category": "loans", "rating": 3, "message": "Feedback"
    })
    assert response.status_code == 400

def test_admin_list_requires_key(client):
    assert client.get("/v1/feedback").status_code == 401
    response = client.get("/v1/feedback", headers={"X-API-Key": "test-secret"})
    assert response.status_code == 200
    assert response.json["count"] == 0

def test_get_feedback(client):
    created = client.post("/v1/feedback", json={
        "category": "mobile_banking", "rating": 4, "message": "Good app"
    }).json
    response = client.get(
        f"/v1/feedback/{created['id']}", headers={"X-API-Key": "test-secret"}
    )
    assert response.status_code == 200
    assert response.json["id"] == created["id"]

def test_missing_feedback(client):
    response = client.get(
        "/v1/feedback/not-found", headers={"X-API-Key": "test-secret"}
    )
    assert response.status_code == 404

def test_reject_empty_message(client):
    response = client.post("/v1/feedback", json={
        "category": "other", "rating": 2, "message": " "
    })
    assert response.status_code == 400
