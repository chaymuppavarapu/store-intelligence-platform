from fastapi import APIRouter
from app.store import EVENTS
import pandas as pd
import logging

router = APIRouter()

logger = logging.getLogger(__name__)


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

        event_type = event["event_type"]
        visitor_id = event["visitor_id"]

        if event_type in ["ENTRY", "REENTRY"]:
            entry_visitors.add(visitor_id)

        if event_type in ["ZONE_ENTER", "ZONE_DWELL"]:
            zone_visitors.add(visitor_id)

        if event_type in [
            "BILLING_QUEUE_JOIN",
            "BILLING_QUEUE_DWELL",
            "BILLING_QUEUE_EXIT"
        ]:
            billing_visitors.add(visitor_id)

    purchase_count = 0

    try:
        pos_df = pd.read_csv("data/pos_transactions.csv")
        purchase_count = len(pos_df[pos_df["store_id"] == store_id])

    except FileNotFoundError:
        logger.warning("POS transactions file not found; purchase count defaulting to 0")

    except Exception as e:
        logger.error(f"Failed to read POS transactions: {e}")

    return {
        "store_id": store_id,
        "stages": [
            {"name": "Entry",         "count": len(entry_visitors)},
            {"name": "Zone Visit",    "count": len(zone_visitors)},
            {"name": "Billing Queue", "count": len(billing_visitors)},
            {"name": "Purchase",      "count": purchase_count},
        ]
    }