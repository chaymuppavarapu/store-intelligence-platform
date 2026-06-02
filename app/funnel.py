from fastapi import APIRouter
from app.store import EVENTS

router = APIRouter()


@router.get("/stores/{store_id}/funnel")
def funnel(store_id: str):

    store_events = [
        e for e in EVENTS
        if e["store_id"] == store_id
        and not e.get("is_staff", False)
    ]

    entry_visitors = set()
    zone_visitors = set()
    billing_visitors = set()

    for event in store_events:

        if event["event_type"] == "ENTRY":
            entry_visitors.add(event["visitor_id"])

        if event["event_type"] in [
            "ZONE_ENTER",
            "ZONE_DWELL"
        ]:
            zone_visitors.add(event["visitor_id"])

        if event["event_type"] == "BILLING_VISIT":
            billing_visitors.add(event["visitor_id"])

    return {
        "store_id": store_id,
        "stages": [
            {
                "name": "Entry",
                "count": len(entry_visitors)
            },
            {
                "name": "Zone Visit",
                "count": len(zone_visitors)
            },
            {
                "name": "Billing",
                "count": len(billing_visitors)
            }
        ]
    }