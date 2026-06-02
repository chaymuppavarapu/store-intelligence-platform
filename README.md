# Store Intelligence Platform

## Overview

Store Intelligence Platform is an end-to-end retail analytics system that transforms raw CCTV footage into actionable business insights.

The platform detects and tracks visitors in retail environments, generates structured behavioral events, and exposes analytics through a FastAPI-powered intelligence layer. The system is designed to help retail operators understand customer traffic, engagement patterns, store performance, and operational anomalies.

Key capabilities include visitor entry/exit detection, re-entry identification, staff exclusion, funnel analytics, zone heatmaps, anomaly detection, and event-driven store metrics.

---

## Problem Statement

Retail stores generate large volumes of CCTV footage, but extracting actionable intelligence from video streams remains challenging.

Store operators need answers to questions such as:

* How many customers entered the store?
* Which zones received the highest engagement?
* Where are visitors dropping off in the purchase journey?
* Are there unusual traffic patterns or operational anomalies?
* How can staff activity be excluded from customer analytics?

This project addresses these challenges by converting video streams into structured events and analytics.

---

## Solution Architecture

```text
Raw CCTV Video
      |
      v
YOLOv8 Person Detection
      |
      v
ByteTrack Multi-Object Tracking
      |
      v
ENTRY / EXIT / REENTRY Events
      |
      v
JSONL Event Stream
      |
      v
FastAPI Intelligence API
      |
      +--> Store Metrics
      +--> Funnel Analytics
      +--> Zone Heatmaps
      +--> Anomaly Detection
      +--> Health Monitoring
```

---

## Technical Stack

### Computer Vision

* YOLOv8 (Person Detection)
* ByteTrack (Multi-Object Tracking)
* OpenCV (Video Processing)

### Backend

* FastAPI
* Pydantic
* Python

### Infrastructure

* Docker
* Docker Compose

### Testing

* Pytest

---

## Key Features

### Visitor Detection Pipeline

* YOLOv8-based person detection
* ByteTrack-based identity tracking
* Entry detection using line crossing
* Exit detection using line crossing
* Re-entry detection using visitor state tracking
* Structured event generation

### Analytics Engine

* Store traffic metrics
* Visitor funnel analytics
* Zone engagement heatmaps
* Operational anomaly detection
* Staff exclusion from customer analytics

### Engineering Features

* Idempotent event ingestion
* Structured request logging
* Health monitoring endpoint
* Graceful exception handling
* Dockerized deployment
* Automated test suite

---

## Event Schema

Every generated event follows a standardized schema:

```json
{
  "event_id": "uuid",
  "store_id": "STORE_BRIGADE_001",
  "camera_id": "CAM_3",
  "visitor_id": "VIS_12",
  "event_type": "ENTRY",
  "timestamp": "2026-05-30T17:52:58.232383",
  "zone_id": null,
  "dwell_ms": 0,
  "is_staff": false,
  "confidence": 0.90,
  "metadata": {
    "queue_depth": null,
    "sku_zone": null,
    "session_seq": 1
  }
}
```

---

## Project Structure

```text
store-inteligence/
│
├── app/
│   ├── main.py
│   ├── funnel.py
│   ├── heatmap.py
│   ├── anomalies.py
│   └── store.py
│
├── pipeline/
│   ├── emit.py
│   ├── entry_exit_events.py
│   └── load_events.py
│
├── tests/
│
├── data/
│   ├── videos/
│   └── events/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── DESIGN.md
└── CHOICES.md
```

---

## Installation

### Clone Repository

```bash
git clone <repository-url>
cd store-inteligence
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Detection Pipeline

Generate visitor events from CCTV footage:

```bash
python pipeline\entry_exit_events.py
```

Generated events are stored at:

```text
data/events/events.jsonl
```

---

## Running the API

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

API URL:

```text
http://localhost:8000
```

Swagger Documentation:

```text
http://localhost:8000/docs
```

---

## Docker Deployment

Build:

```bash
docker compose build
```

Run:

```bash
docker compose up
```

Health Check:

```text
http://localhost:8000/health
```

---

## API Endpoints

### Health

```http
GET /health
```

### Event Ingestion

```http
POST /events/ingest
```

### Store Metrics

```http
GET /stores/{store_id}/metrics
```

### Funnel Analytics

```http
GET /stores/{store_id}/funnel
```

### Zone Heatmap

```http
GET /stores/{store_id}/heatmap
```

### Anomaly Detection

```http
GET /stores/{store_id}/anomalies
```

### Debug Events

```http
GET /debug/events
```

---

## Example Metrics Response

```json
{
  "store_id": "STORE_BLR_002",
  "unique_visitors": 25,
  "event_count": 120
}
```

---

## Testing

Run the complete test suite:

```bash
pytest -v
```

Current Status:

```text
10 passed
0 failed
```

Test coverage includes:

* Health endpoint validation
* Metrics endpoint validation
* Funnel analytics
* Heatmap generation
* Anomaly detection
* Unknown store handling
* Staff exclusion
* Idempotent ingestion
* Health monitoring

---

## Design Decisions

Major architectural and engineering decisions are documented in:

* DESIGN.md
* CHOICES.md

These documents explain system architecture, trade-offs, implementation choices, and AI-assisted development workflow.

---

## Future Enhancements

* Queue depth analytics
* Purchase conversion analytics
* Real-time dashboard
* Multi-store aggregation
* Distributed event storage
* Advanced customer journey analysis

---

## Submission Highlights

* YOLOv8 + ByteTrack based detection pipeline
* Re-entry detection support
* Staff exclusion support
* Idempotent event ingestion
* Structured event schema
* FastAPI analytics platform
* Dockerized deployment
* Automated testing (10 passing tests)
* Comprehensive engineering documentation

Built as part of the Store Intelligence Engineering Challenge.
