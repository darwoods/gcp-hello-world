from fastapi.testclient import TestClient

from gcp_hello_world.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_api_greet_endpoint():
    response = client.get("/api/greet", params={"name": "Developer"})
    assert response.status_code == 200
    payload = response.json()
    assert "Developer" in payload["message"]
    assert "timestamp" in payload


def test_gradio_ui_mounted_at_root():
    response = client.get("/")
    assert response.status_code == 200
