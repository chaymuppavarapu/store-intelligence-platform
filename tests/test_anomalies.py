import sys
from pathlib import Path

sys.path.append(
    str(
        Path(__file__).resolve().parent.parent
    )
)

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_anomalies():

    response = client.get(
        "/stores/STORE_BRIGADE_001/anomalies"
    )

    assert response.status_code == 200

    data = response.json()

    assert "anomalies" in data