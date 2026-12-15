from fastapi.testclient import TestClient

from backend.main import make_app


def test_first_investigation(tmp_path):
    with TestClient(make_app("sqlite:///" + str(tmp_path / "test.db"))) as client:
        assert client.get("/ready").status_code == 200
        assert client.get("/").status_code == 200
        incident = client.post("/api/incidents", json={"scenario": "TF-001"}).json()
        report = client.post("/api/incidents/" + incident["id"] + "/investigate").json()
        assert report["diagnosis"] == "pool_capacity"
        assert set(report["citations"]) <= {e["id"] for e in incident["payload"]["evidence"]}
        assert client.get("/api/incidents").json()[0]["id"] == incident["id"]
        assert client.post("/api/incidents", json={}).status_code == 422
        assert client.post("/api/incidents", json={"scenario": "TF-999"}).status_code == 422
