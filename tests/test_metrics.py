import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_metrics():

    response = client.get(
        "/stores/STORE_BRIGADE_001/metrics"
    )

    assert response.status_code == 200

    data = response.json()

    assert "store_id" in data
    assert "event_count" in data