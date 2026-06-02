# PROMPT:
# Generate a FastAPI test for an enhanced
# health endpoint.

# CHANGES MADE:
# Adapted for Store Intelligence API.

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


def test_health_details():

    response = client.get(
        "/health"
    )

    assert response.status_code == 200

    data = response.json()

    assert "status" in data
    assert "events_loaded" in data
    assert "last_event_timestamp" in data
    assert "warning" in data