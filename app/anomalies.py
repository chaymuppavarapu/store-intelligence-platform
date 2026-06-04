from fastapi import APIRouter
from app.store import EVENTS

router = APIRouter()


@router.get("/stores/{store_id}/anomalies")
def anomalies(store_id: str):

    store_events = [
        e for e in EVENTS
        if e["store_id"] == store_id
        and not e.get("is_staff", False)
    ]

    anomalies = []

    unique_visitors = len(
        set(
            e["visitor_id"]
            for e in store_events
        )
    )

    if unique_visitors < 2:

        anomalies.append({
            "severity": "WARN",
            "type": "LOW_TRAFFIC",
            "description":
                "Very low visitor activity detected",
            "suggested_action":
                "Review store traffic patterns"
        })

    exit_count = len([
        e for e in store_events
        if e["event_type"] == "EXIT"
    ])

    entry_count = len([
        e for e in store_events
        if e["event_type"] in [
            "ENTRY",
            "REENTRY"
        ]
    ])

    if exit_count > entry_count:

        anomalies.append({
            "severity": "INFO",
            "type": "EXIT_GT_ENTRY",
            "description":
                "More exits than entries detected",
            "suggested_action":
                "Verify tracking accuracy"
        })

    return {
        "store_id": store_id,
        "anomalies": anomalies
    }