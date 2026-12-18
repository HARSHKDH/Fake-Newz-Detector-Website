import pytest
from fastapi.testclient import TestClient
from trinetra_ml.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Trinetra AI Verification Engine"
    assert data["status"] == "online"
    assert "sources" in data
    assert isinstance(data["sources"], list)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_analyze_missing_input():
    response = client.post("/analyze", json={})
    assert response.status_code == 422
    # FastAPI returns a simple string detail for this custom HTTPException
    assert response.json()["detail"] == "Provide either 'text' or 'url'."
