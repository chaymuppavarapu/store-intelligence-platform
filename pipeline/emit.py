import json
import uuid
from datetime import datetime


EVENT_FILE = "data/events/events.jsonl"


def emit_event(
    visitor_id,
    event_type,
    camera_id="CAM_3",
    store_id="STORE_BRIGADE_001"
):

    event = {
        "event_id": str(uuid.uuid4()),
        "store_id": store_id,
        "camera_id": camera_id,
        "visitor_id": visitor_id,
        "event_type": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        "zone_id": None,
        "dwell_ms": 0,
        "is_staff": False,
        "confidence": 0.90,
        "metadata": {
            "queue_depth": None,
            "sku_zone": None,
            "session_seq": 1
        }
    }

    with open(EVENT_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")

    print(f"Event emitted: {event_type} {visitor_id}")