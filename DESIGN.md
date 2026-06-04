# DESIGN.md

# Store Intelligence Platform – System Design

## 1. System Overview

The Store Intelligence Platform converts retail CCTV footage into structured behavioral events and actionable business analytics.

The system processes video streams using computer vision and multi-object tracking techniques, generates standardized retail events, and exposes analytics through a FastAPI-based intelligence layer.

The primary objective is to transform unstructured video into business intelligence that can be consumed by retail operators, dashboards, and downstream analytics systems.

---

# 2. High-Level Architecture

```text
Retail CCTV Video
        |
        v
YOLOv8 Person Detection
        |
        v
ByteTrack Multi-Object Tracking
        |
        v
Event Generation Layer
        |
        +--> ENTRY
        +--> EXIT
        +--> REENTRY
        +--> ZONE_ENTER
        +--> ZONE_DWELL
        +--> ZONE_EXIT
        +--> BILLING_QUEUE_JOIN
        +--> BILLING_QUEUE_DWELL
        +--> BILLING_QUEUE_EXIT
        +--> BILLING_QUEUE_ABANDON
        |
        v
events.jsonl
        |
        v
Event Ingestion API
        |
        v
Analytics Engine
        |
        +--> Metrics
        +--> Funnel Analytics
        +--> Heatmaps
        +--> Anomaly Detection
```

---

# 3. Video Processing Pipelines

The platform uses three independent computer vision pipelines.

## 3.1 Entry and Exit Pipeline

### Input

* Entrance camera footage

### Processing Steps

1. Detect people using YOLOv8.
2. Track identities using ByteTrack.
3. Compute the vertical center point of each tracked person.
4. Monitor movement relative to a predefined entry line.
5. Generate visitor events.

### Generated Events

* ENTRY
* EXIT
* REENTRY

### Purpose

* Visitor counting
* Traffic measurement
* Customer flow analytics

---

## 3.2 Zone Analytics Pipeline

### Input

* Product-zone camera footage

### Processing Steps

1. Detect visitors.
2. Track visitor movement.
3. Evaluate whether visitors enter a predefined zone.
4. Measure dwell duration.
5. Generate engagement events.

### Generated Events

* ZONE_ENTER
* ZONE_DWELL
* ZONE_EXIT

### Purpose

* Product engagement analysis
* Heatmap generation
* Customer journey tracking

---

## 3.3 Billing Analytics Pipeline

### Input

* Billing-counter camera footage

### Processing Steps

1. Detect visitors near checkout.
2. Track movement through the billing area.
3. Measure queue dwell duration.
4. Detect checkout completion or abandonment.

### Generated Events

* BILLING_QUEUE_JOIN
* BILLING_QUEUE_DWELL
* BILLING_QUEUE_EXIT
* BILLING_QUEUE_ABANDON

### Purpose

* Queue monitoring
* Checkout analytics
* Funnel measurement

---

# 4. Detection and Tracking Design

## Person Detection

YOLOv8 is used for person detection in CCTV footage.

### Reasons

* Strong detection accuracy
* Fast inference speed
* Easy deployment
* Robust retail-scene performance

### Output

```text
Bounding Box
Class ID
Confidence Score
```

---

## Multi-Object Tracking

ByteTrack is used to maintain visitor identities across frames.

### Responsibilities

* Associate detections over time
* Maintain stable track identifiers
* Enable event generation from motion patterns

### Output

```text
VIS_1
VIS_2
VIS_3
...
```

These identifiers are used to construct customer journeys and behavioral events.

---

# 5. Event Generation Architecture

The event generation layer converts tracking signals into business events.

Each event contains:

* Unique event identifier
* Visitor identifier
* Store identifier
* Camera identifier
* Event type
* Timestamp
* Confidence score
* Optional zone information

### Example

```json
{
  "event_id": "...",
  "visitor_id": "VIS_12",
  "event_type": "ZONE_ENTER"
}
```

### Benefits

* Simple downstream integration
* Consistent analytics inputs
* Easy debugging and replay
* Clear separation between computer vision and business analytics

---

# 6. Confidence Calibration

The platform propagates YOLOv8 detection confidence into every emitted event.

### Example

```json
{
  "event_type": "ENTRY",
  "confidence": 0.84
}
```

### Purpose

This enables:

* Confidence-aware analytics
* Event quality auditing
* Low-confidence event filtering

The confidence score represents detector certainty and is preserved throughout the event pipeline.

---

# 7. Event Schema Design

All generated events conform to a standardized schema.

Core fields include:

```text
event_id
store_id
camera_id
visitor_id
event_type
timestamp
zone_id
dwell_ms
is_staff
confidence
metadata
```

### Design Goals

* Schema consistency
* Extensibility
* Analytics compatibility
* Validation simplicity

Every event receives:

* A globally unique UUID
* ISO-8601 timestamp
* Explicit event type
* Confidence value

This ensures schema compliance and replayability.

---

# 8. Event Storage Design

Generated events are stored in:

```text
data/events/events.jsonl
```

### Why JSONL

* Human readable
* Append friendly
* Easy validation
* Event-stream compatible
* Simple ingestion workflow

Each line represents exactly one event.

---

# 9. API Architecture

The analytics layer is implemented using FastAPI.

### Core Endpoints

| Endpoint               | Purpose               |
| ---------------------- | --------------------- |
| /health                | Service health        |
| /events/ingest         | Event ingestion       |
| /stores/{id}/metrics   | Store metrics         |
| /stores/{id}/funnel    | Funnel analytics      |
| /stores/{id}/heatmap   | Zone analytics        |
| /stores/{id}/anomalies | Operational anomalies |
| /debug/events          | Event inspection      |

### Supporting Features

* Structured logging
* Exception handling
* Event deduplication
* Schema validation

---

# 10. Analytics Design

## Metrics

Calculates:

* Unique visitors
* Event volume
* Revenue (if POS data exists)
* Conversion metrics

---

## Funnel Analytics

Customer journey stages:

```text
ENTRY / REENTRY
        ↓
ZONE_VISIT
        ↓
BILLING
```

Unique visitors are counted at each stage.

---

## Heatmap Analytics

Zone engagement is computed from:

```text
ZONE_ENTER
ZONE_DWELL
ZONE_EXIT
```

events.

Results are aggregated by zone identifier.

---

## Anomaly Detection

Current anomaly rules include:

* Very low traffic
* More exits than entries

Each anomaly contains:

* Severity
* Description
* Suggested action

---

# 11. Reliability and Production Considerations

The platform includes:

* Structured request logging
* Global exception handling
* Idempotent event ingestion
* Event deduplication
* Docker deployment support
* Automated API testing

These capabilities improve maintainability and operational reliability.

---

# 12. AI-Assisted Decisions

AI tools were used as engineering assistants during development.

AI assistance supported:

* Architecture exploration
* API design reviews
* Debugging discussions
* Documentation drafting
* Test generation
* Design trade-off analysis

All implementation, validation, testing, and final engineering decisions were reviewed and verified manually.

AI accelerated development while maintaining human ownership of architectural and implementation decisions.

---

# 13. Known Limitations

## Re-Entry Detection

Re-entry detection is based on tracker continuity and visitor state transitions.

Because ByteTrack is not a full re-identification system, re-entry handling should be considered approximate.

Future implementations could use appearance-based person re-identification.

---

## Staff Identification

The event schema supports staff exclusion through the `is_staff` field.

Automated staff classification is not implemented in the MVP and is identified as future work.

---

## Storage Layer

Events are currently stored as JSONL files and loaded into an in-memory event store.

Future versions could integrate:

* PostgreSQL
* Kafka
* Cloud-native event pipelines

---

# 14. Future Improvements

Potential enhancements include:

* Person re-identification
* Multi-camera tracking
* Automated staff detection
* Real-time stream processing
* Queue depth estimation
* Distributed event storage
* Interactive dashboards
* Advanced customer journey analytics

---

# Conclusion

The Store Intelligence Platform demonstrates a complete end-to-end retail analytics workflow that converts CCTV footage into structured behavioral events and business insights.

The architecture is modular, extensible, and designed to support future production-scale enhancements while remaining simple enough for rapid development, evaluation, and deployment.
