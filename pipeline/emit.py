import json
import uuid
import os
from datetime import datetime

EVENT_FILE = "data/events/events.jsonl"

print(
    "EVENT FILE:",
    os.path.abspath(EVENT_FILE)
)


def emit_event(
    visitor_id,
    event_type,
    camera_id="CAM_3",
    store_id="STORE_BRIGADE_001",
    zone_id=None,
    dwell_ms=0,
    is_staff=False,
    confidence=0.90,
    metadata=None
):

    if metadata is None:
        metadata = {
            "queue_depth": None,
            "sku_zone": None,
            "session_seq": 1
        }

    event = {
        "event_id": str(uuid.uuid4()),
        "store_id": store_id,
        "camera_id": camera_id,
        "visitor_id": visitor_id,
        "event_type": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        "zone_id": zone_id,
        "dwell_ms": dwell_ms,
        "is_staff": is_staff,
        "confidence": confidence,
        "metadata": metadata
    }

    # Ensure directory exists
    os.makedirs(
        os.path.dirname(EVENT_FILE),
        exist_ok=True
    )

    with open(
        EVENT_FILE,
        "a",
        encoding="utf-8"
    ) as f:

        f.write(
            json.dumps(event)
            + "\n"
        )

    print(
        f"Event emitted: "
        f"{event_type} "
        f"{visitor_id}"
    )

    return event