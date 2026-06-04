# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate behavior for unknown stores. Ensure the metrics endpoint returns a valid response and identifies the requested store even if no events exist.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header added; no changes to assertions or test logic.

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


def test_unknown_store_metrics():

    response = client.get(
        "/stores/UNKNOWN_STORE/metrics"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["store_id"] == "UNKNOWN_STORE"