from fastapi.testclient import TestClient
from bumble.api import app

def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_agent_discovery_endpoint():
    client = TestClient(app)
    response = client.get("/v1/agents")
    assert response.status_code == 200
    assert "planner" in {item["agent_id"] for item in response.json()}
