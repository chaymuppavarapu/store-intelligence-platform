# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate idempotent ingestion at POST /events/ingest. Ensure duplicate events (by event_id) are detected and counted as duplicates and that only unique events persist.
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
from app.store import EVENTS

client = TestClient(app)


def test_idempotent_ingest():

    EVENTS.clear()

    payload = [
        {
            "event_id": "EVT_001",
            "store_id": "STORE_TEST",
            "camera_id": "CAM_1",
            "visitor_id": "VIS_1",
            "event_type": "ENTRY",
            "timestamp": "2026-01-01T00:00:00Z",
            "zone_id": None,
            "dwell_ms": 0,
            "is_staff": False,
            "confidence": 0.9,
            "metadata": {}
        }
    ]

    response1 = client.post(
        "/events/ingest",
        json=payload
    )

    response2 = client.post(
        "/events/ingest",
        json=payload
    )

    assert response1.status_code == 200
    assert response2.status_code == 200

    data2 = response2.json()

    assert data2["duplicates"] == 1

    assert len(EVENTS) == 1