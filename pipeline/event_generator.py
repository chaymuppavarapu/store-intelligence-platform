import json
import uuid
from datetime import datetime

events = []

event = {
    "event_id": str(uuid.uuid4()),
    "store_id": "STORE_BRIGADE_001",
    "camera_id": "CAM_4",
    "visitor_id": "STAFF_001",
    "event_type": "ZONE_ENTER",
    "timestamp": datetime.utcnow().isoformat(),
    "zone_id": "BACKROOM",
    "dwell_ms": 0,
    "is_staff": True,
    "confidence": 0.95,
    "metadata": {
        "queue_depth": None,
        "sku_zone": None,
        "session_seq": 1
    }
}

events.append(event)

with open("data/events/events.jsonl", "w") as f:
    for e in events:
        f.write(json.dumps(e) + "\n")

print("Event file created.")