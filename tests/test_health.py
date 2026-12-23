from fastapi.testclient import TestClient
from twiggy.main import app

client=TestClient(app)

def test_health_success():
    response=client.get("/health")

    assert response.status_code ==200
    assert response.json() == {"status": "ok"}

def test_unknown_endpoint():
    response=client.get("/unknown")

    assert response.status_code ==404

def test_invalid_http_method():
    response=client.post("/health")

    assert response.status_code == 405

