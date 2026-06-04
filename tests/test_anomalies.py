# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate the anomalies endpoint. Verify HTTP 200, response structure contains an "anomalies" list, and detect low-traffic or exit/entry anomalies as applicable.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header standardized and placed before imports; no changes to assertions or test logic.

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