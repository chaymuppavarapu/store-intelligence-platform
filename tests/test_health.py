# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate the FastAPI health endpoint. Verify status code, response structure, and that the service reports healthy status and event-loading metadata where applicable. Include edge cases for empty event state.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header added; no changes to assertions or test logic.

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"