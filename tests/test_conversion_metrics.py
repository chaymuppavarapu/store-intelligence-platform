# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate conversion and revenue metrics in the metrics endpoint. Verify fields such as transactions, conversion_rate, and revenue_inr are present and well-formed.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header added; no changes to assertions or test logic.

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