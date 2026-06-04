import uuid
import time
import json
import logging

import pandas as pd

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from fastapi.responses import FileResponse
from threading import Lock

from app.store import EVENTS
from app.funnel import router as funnel_router
from app.heatmap import router as heatmap_router
from app.anomalies import router as anomalies_router

app = FastAPI(title="Store Intelligence API")

logger = logging.getLogger(__name__)

events_lock = Lock()


@app.middleware("http")
async def structured_logging(request: Request, call_next):
    trace_id = str(uuid.uuid4())
    start_time = time.time()

    response = await call_next(request)

    latency_ms = int((time.time() - start_time) * 1000)

    logger.info(json.dumps({
        "trace_id": trace_id,
        "endpoint": str(request.url.path),
        "method": request.method,
        "status_code": response.status_code,
        "latency_ms": latency_ms
    }))

    return response


@app.exception_handler(Exception)
async def handle_exception(request: Request, exc: Exception):
    logger.error(json.dumps({
        "path": str(request.url.path),
        "error": str(exc)
    }))

    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": str(exc)
        }
    )


app.include_router(funnel_router)
app.include_router(heatmap_router)
app.include_router(anomalies_router)


class Event(BaseModel):
    event_id: str
    store_id: str
    camera_id: str
    visitor_id: str
    event_type: str
    timestamp: str
    zone_id: Optional[str] = None
    dwell_ms: int
    is_staff: bool
    confidence: float
    metadata: Dict[str, Any]


@app.get("/")
def root():
    return {"message": "Store Intelligence API Running"}


@app.get("/health")
def health():
    last_event_timestamp = EVENTS[-1].get("timestamp") if EVENTS else None

    return {
        "status": "healthy",
        "events_loaded": len(EVENTS),
        "last_event_timestamp": last_event_timestamp,
        "warning": "NO_EVENTS_INGESTED" if not EVENTS else None
    }


@app.post("/events/ingest")
def ingest(events: List[Event]):
    inserted = 0
    duplicates = 0

    with events_lock:
        existing_ids = {e["event_id"] for e in EVENTS}

        for event in events:
            event_data = event.model_dump()

            if event_data["event_id"] in existing_ids:
                duplicates += 1
                continue

            EVENTS.append(event_data)
            existing_ids.add(event_data["event_id"])
            inserted += 1

    return {
        "status": "success",
        "inserted": inserted,
        "duplicates": duplicates
    }


@app.get("/debug/events")
def debug_events():
    return EVENTS


@app.get("/dashboard")
def dashboard():
    return FileResponse("dashboard.html")


@app.get("/stores/{store_id}/metrics")
def metrics(store_id: str):

    store_events = [e for e in EVENTS if e["store_id"] == store_id]

    if not store_events:
        raise HTTPException(
            status_code=404,
            detail=f"No events found for store '{store_id}'"
        )

    customer_events = [
        e for e in store_events
        if not e.get("is_staff", False)
    ]

    unique_visitors = len(set(e["visitor_id"] for e in customer_events))

    transaction_count = 0
    revenue = 0.0
    conversion_rate = 0.0
    avg_dwell_per_zone = {}
    abandonment_rate = 0.0

    zone_dwells = {}

    for event in customer_events:
        if event["event_type"] == "ZONE_DWELL":
            zone_id = event.get("zone_id")
            if not zone_id:
                continue
            zone_dwells.setdefault(zone_id, []).append(event.get("dwell_ms", 0))

    for zone_id, dwells in zone_dwells.items():
        if dwells:
            avg_dwell_per_zone[zone_id] = round(sum(dwells) / len(dwells), 2)

    billing_joins = len([
        e for e in customer_events
        if e["event_type"] == "BILLING_QUEUE_JOIN"
    ])

    billing_exits = len([
        e for e in customer_events
        if e["event_type"] == "BILLING_QUEUE_EXIT"
    ])

    billing_abandons = len([
        e for e in customer_events
        if e["event_type"] == "BILLING_QUEUE_ABANDON"
    ])

    queue_depth = max(0, billing_joins - billing_exits - billing_abandons)

    if billing_joins > 0:
        abandonment_rate = round(billing_abandons / billing_joins, 2)

    try:
        pos_df = pd.read_csv("data/pos_transactions.csv")
        store_transactions = pos_df[pos_df["store_id"] == store_id]
        transaction_count = len(store_transactions)
        revenue = float(store_transactions["basket_value_inr"].sum())

        if unique_visitors > 0:
            conversion_rate = round(transaction_count / unique_visitors, 2)

    except FileNotFoundError:
        logger.warning("POS transactions file not found; skipping POS metrics")

    except Exception as e:
        logger.error(f"Failed to read POS transactions: {e}")

    return {
        "store_id": store_id,
        "unique_visitors": unique_visitors,
        "event_count": len(customer_events),
        "transactions": transaction_count,
        "conversion_rate": conversion_rate,
        "revenue_inr": revenue,
        "avg_dwell_per_zone": avg_dwell_per_zone,
        "queue_depth": queue_depth,
        "abandonment_rate": abandonment_rate
    }