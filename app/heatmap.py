from fastapi import APIRouter
from app.store import EVENTS

router = APIRouter()


@router.get("/stores/{store_id}/heatmap")
def heatmap(store_id: str):

    store_events = [
        e for e in EVENTS
        if e["store_id"] == store_id
        and not e.get("is_staff", False)
    ]

    zone_counts = {}

    for event in store_events:

        zone_id = event.get("zone_id")

        if zone_id is None:
            continue

        zone_counts[zone_id] = (
            zone_counts.get(zone_id, 0) + 1
        )

    return {
        "store_id": store_id,
        "zones": zone_counts
    }