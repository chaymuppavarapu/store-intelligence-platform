from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_metrics_endpoint():

    response = client.get(
        "/stores/STORE_BRIGADE_001/metrics"
    )

    assert response.status_code == 200

    data = response.json()

    assert "transactions" in data
    assert "conversion_rate" in data
    assert "revenue_inr" in data