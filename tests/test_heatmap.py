# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate the heatmap endpoint. Verify HTTP 200 and that the response includes a "zones" mapping for the requested store. Consider staff exclusion behavior.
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


def test_heatmap():

    response = client.get(
        "/stores/STORE_BRIGADE_001/heatmap"
    )

    assert response.status_code == 200

    data = response.json()

    assert "zones" in data