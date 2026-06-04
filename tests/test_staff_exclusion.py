# PROMPT:
# AI-assisted prompt: Generate pytest tests to validate staff exclusion in store metrics. Ensure events marked as staff (is_staff=True) are excluded from customer-facing metrics like unique_visitors.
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


def test_staff_exclusion():

    EVENTS.clear()

    EVENTS.append(
        {
            "event_id": "1",
            "store_id": "STORE_TEST",
            "camera_id": "CAM_1",
            "visitor_id": "STAFF_001",
            "event_type": "ENTRY",
            "timestamp": "2026-01-01",
            "zone_id": None,
            "dwell_ms": 0,
            "is_staff": True,
            "confidence": 1.0,
            "metadata": {}
        }
    )

    EVENTS.append(
        {
            "event_id": "2",
            "store_id": "STORE_TEST",
            "camera_id": "CAM_1",
            "visitor_id": "VIS_001",
            "event_type": "ENTRY",
            "timestamp": "2026-01-01",
            "zone_id": None,
            "dwell_ms": 0,
            "is_staff": False,
            "confidence": 1.0,
            "metadata": {}
        }
    )

    response = client.get(
        "/stores/STORE_TEST/metrics"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["unique_visitors"] == 1