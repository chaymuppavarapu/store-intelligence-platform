# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate the funnel analytics endpoint. Confirm HTTP 200, presence of the "stages" field, and that stage counts are reported for the requested store.
#
# CHANGES MADE:
# AI-assisted test generation followed by manual review. Header added; no changes to assertions or test logic.

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_funnel():

    response = client.get(
        "/stores/STORE_BRIGADE_001/funnel"
    )

    assert response.status_code == 200

    data = response.json()

    assert "stages" in data