# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate detailed health endpoint fields. Verify presence of status, events_loaded, last_event_timestamp, and warning keys and their expected types.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header standardized; no changes to assertions or test logic.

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