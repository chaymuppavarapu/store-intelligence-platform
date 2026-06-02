import uuid
import time
import json
import logging

import pandas as pd

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from fastapi.responses import FileResponse

from app.store import EVENTS
from app.funnel import router as funnel_router
from app.heatmap import router as heatmap_router
from app.anomalies import router as anomalies_router

app = FastAPI(title="Store Intelligence API")


@app.middleware("http")
async def structured_logging(
    request: Request,
    call_next
):
    trace_id = str(uuid.uuid4())

    start_time = time.time()

    response = await call_next(
        request
    )

    latency_ms = int(
        (time.time() - start_time) * 1000
    )

    log = {
        "trace_id": trace_id,
        "endpoint": str(request.url.path),
        "method": request.method,
        "status_code": response.status_code,
        "latency_ms": latency_ms
    }

    logging.info(
        json.dumps(log)
    )

    return response


@app.exception_handler(Exception)
async def handle_exception(
    request: Request,
    exc: Exception
):
    logging.error(
        json.dumps({
            "path": str(request.url.path),
            "error": str(exc)
        })
    )

    return JSONResponse(
        status_code=503,
        content={
            "error": "service_unavailable",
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
    zone_id: Optional[str]
    dwell_ms: int
    is_staff: bool
    confidence: float
    metadata: Dict[str, Any]


@app.get("/")
def root():
    return {
        "message": "Store Intelligence API Running"
    }


@app.get("/health")
def health():

    last_event_timestamp = None

    if EVENTS:
        last_event_timestamp = EVENTS[-1].get(
            "timestamp"
        )

    warning = None

    if len(EVENTS) == 0:
        warning = "NO_EVENTS_INGESTED"

    return {
        "status": "healthy",
        "events_loaded": len(EVENTS),
        "last_event_timestamp":
            last_event_timestamp,
        "warning": warning
    }


@app.post("/events/ingest")
def ingest(events: List[Event]):

    inserted = 0
    duplicates = 0

    existing_ids = {
        e["event_id"]
        for e in EVENTS
    }

    for event in events:

        event_data = event.model_dump()

        if event_data["event_id"] in existing_ids:
            duplicates += 1
            continue

        EVENTS.append(event_data)

        existing_ids.add(
            event_data["event_id"]
        )   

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
    return FileResponse(
        "dashboard.html"
    )

@app.get("/stores/{store_id}/metrics")
def metrics(store_id: str):

    print("METRICS VERSION 2 LOADED")

    store_events = [
        e for e in EVENTS
        if e["store_id"] == store_id
    ]

    customer_events = [
        e for e in store_events
        if not e.get("is_staff", False)
    ]

    unique_visitors = len(
        set(
            e["visitor_id"]
            for e in customer_events
        )
    )

    transaction_count = 0
    revenue = 0.0
    conversion_rate = 0.0

    try:

        pos_df = pd.read_csv(
            "data/pos_transactions.csv"
        )

        store_transactions = pos_df[
            pos_df["store_id"] == store_id
        ]

        transaction_count = len(
            store_transactions
        )

        revenue = float(
            store_transactions[
                "basket_value_inr"
            ].sum()
        )

        if unique_visitors > 0:

            conversion_rate = round(
                transaction_count /
                unique_visitors,
                2
            )

    except Exception:

        pass

    return {
        "store_id": store_id,
        "unique_visitors": unique_visitors,
        "event_count": len(customer_events),
        "transactions": transaction_count,
        "conversion_rate": conversion_rate,
        "revenue_inr": revenue
    }
    
    

    