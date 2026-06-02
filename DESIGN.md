# DESIGN.md

# Store Intelligence Platform Design

## Overview

The goal of this project is to transform raw CCTV footage into actionable retail analytics. The system processes video streams from retail stores, detects and tracks visitors, converts behaviour into structured events, and exposes business intelligence through a REST API.

The architecture follows an event-driven pipeline:

Raw CCTV Footage

↓

Detection Layer

↓

Tracking Layer

↓

Event Generation

↓

Event Storage

↓

Analytics API

↓

Store Intelligence Metrics

The design prioritizes simplicity, explainability, and extensibility while maintaining compatibility with the challenge requirements.

---

# Architecture

## Detection Layer

The detection layer processes CCTV footage and identifies people in each frame.

Model used:

* YOLOv8 Nano (yolov8n)

Responsibilities:

* Detect people in video frames
* Produce bounding boxes
* Provide confidence scores
* Operate efficiently on consumer hardware

Output:

```json
{
  "class": "person",
  "confidence": 0.91,
  "bbox": [x1, y1, x2, y2]
}
```

YOLOv8 was selected because it provides a strong balance between inference speed and detection accuracy while requiring minimal configuration.

---

## Tracking Layer

After detection, visitors are tracked across frames.

Tracker used:

* ByteTrack

Responsibilities:

* Maintain visitor identity between frames
* Assign track IDs
* Reduce duplicate counting
* Enable movement analysis

Output:

```json
{
  "track_id": 5,
  "center_x": 540,
  "center_y": 710
}
```

Tracking is required to distinguish individual visitors and support session-level analytics.

---

## Event Generation Layer

The tracking output is converted into behavioural events.

Implemented events:

* ENTRY
* EXIT
* ZONE_ENTER

Future events:

* ZONE_EXIT
* ZONE_DWELL
* REENTRY
* BILLING_QUEUE_JOIN
* BILLING_QUEUE_ABANDON

Entry and exit detection is implemented using line-crossing logic. When a tracked visitor crosses the configured threshold line, an ENTRY or EXIT event is emitted.

Example:

```json
{
  "visitor_id": "VIS_1",
  "event_type": "ENTRY"
}
```

Events are stored in JSONL format.

---

## Event Storage

Generated events are written to:

data/events/events.jsonl

JSONL was chosen because:

* Human-readable
* Easy debugging
* Append-only
* Compatible with batch ingestion

Each line represents a single event.

---

## Intelligence API

The analytics layer is implemented using FastAPI.

Implemented endpoints:

* GET /health
* POST /events/ingest
* GET /stores/{id}/metrics
* GET /stores/{id}/funnel
* GET /stores/{id}/heatmap

Responsibilities:

* Event ingestion
* Metric aggregation
* Funnel analytics
* Zone analytics
* Service health reporting

The API acts as the intelligence surface for downstream dashboards and operational tools.

---

# Containerization

The application is containerized using Docker.

Components:

* Dockerfile
* docker-compose.yml

Goals:

* Consistent deployment
* Environment reproducibility
* Simplified evaluation process

The entire application can be started using:

docker compose up

---

# AI-Assisted Decisions

## Decision 1 – Detection Model Selection

AI tools suggested multiple options including YOLOv8, RT-DETR, and MediaPipe.

YOLOv8 was selected because it provided the best trade-off between simplicity, speed, community support, and challenge implementation time.

## Decision 2 – Event Schema Design

AI tools suggested several event formats.

The final schema closely follows the challenge specification while remaining simple enough to debug during development.

## Decision 3 – API Architecture

AI tools suggested both monolithic and service-oriented designs.

A single FastAPI service was selected because it reduced operational complexity and accelerated implementation while still meeting all challenge requirements.

---

# Future Enhancements

* Re-entry detection
* Staff classification
* POS transaction correlation
* Queue depth analytics
* Anomaly detection
* Live dashboard
* Cross-camera visitor re-identification

The current design intentionally focuses on a working end-to-end system while leaving clear extension points for future development.
