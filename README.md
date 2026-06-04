# Store Intelligence Platform

## Overview

Store Intelligence Platform is an end-to-end retail video analytics system that converts CCTV footage into structured customer-behavior events and business intelligence.

The platform uses computer vision and multi-object tracking to detect visitors, track movement through the store, generate behavioral events, and expose analytics through a FastAPI-based intelligence layer.

The system supports:

* Visitor entry and exit detection
* Re-entry detection
* Product-zone engagement tracking
* Billing queue analytics
* Store funnel analytics
* Zone heatmaps
* Operational anomaly detection
* Structured event ingestion and analytics APIs

---

# Problem Statement

Retail stores generate large amounts of CCTV footage, but most of it remains unused for operational decision-making.

Store managers need answers to questions such as:

* How many customers entered the store?
* Which areas of the store receive the most engagement?
* How long do customers spend in product zones?
* How many visitors reach the billing counter?
* Are there unusual traffic patterns or operational issues?
* What is the customer conversion funnel?

This project addresses these challenges by transforming raw video streams into structured retail intelligence.

---

# Solution Architecture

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
Behavior Event Generation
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
FastAPI Analytics Layer
       |
       +--> Metrics
       +--> Funnel
       +--> Heatmap
       +--> Anomalies
```

---

# Technical Stack

## Computer Vision

* YOLOv8 (Person Detection)
* ByteTrack (Multi-Object Tracking)
* OpenCV (Video Processing)

## Backend

* FastAPI
* Pydantic
* Uvicorn

## Data Processing

* Pandas
* NumPy

## Infrastructure

* Docker
* Docker Compose

## Testing

* Pytest

---

# Core Features

## Visitor Entry and Exit Detection

The entry pipeline processes store entrance footage and generates:

* ENTRY
* EXIT
* REENTRY

events using line-crossing logic.

---

## Zone Analytics

The zone pipeline tracks customer interaction within predefined product areas and generates:

* ZONE_ENTER
* ZONE_DWELL
* ZONE_EXIT

events.

These events are used to build engagement heatmaps and customer journey analytics.

---

## Billing Queue Analytics

The billing pipeline monitors the checkout area and generates:

* BILLING_QUEUE_JOIN
* BILLING_QUEUE_DWELL
* BILLING_QUEUE_EXIT
* BILLING_QUEUE_ABANDON

events.

These metrics help analyze checkout performance and customer drop-off.

---

## Store Analytics API

The FastAPI service provides:

### Health Monitoring

```http
GET /health
```

---

### Event Ingestion

```http
POST /events/ingest
```

---

### Store Metrics

```http
GET /stores/{store_id}/metrics
```

Returns:

* Unique visitors
* Event count
* Revenue (if POS data exists)
* Conversion metrics

---

### Funnel Analytics

```http
GET /stores/{store_id}/funnel
```

Tracks visitor progression through:

* Entry
* Zone Visit
* Billing

---

### Zone Heatmaps

```http
GET /stores/{store_id}/heatmap
```

Returns engagement counts per zone.

---

### Anomaly Detection

```http
GET /stores/{store_id}/anomalies
```

Detects conditions such as:

* Low traffic
* Exit anomalies
* Operational issues

---

# Event Schema

All generated events follow a standardized schema.

Example:

```json
{
  "event_id": "8e0c95e5-6d53-47c0-8c52-f9e89d8fd9a1",
  "store_id": "STORE_BRIGADE_001",
  "camera_id": "ENTRY_CAM_01",
  "visitor_id": "VIS_12",
  "event_type": "ENTRY",
  "timestamp": "2026-06-03T18:48:40.851023",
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

# Project Structure

```text
store-inteligence/
│
├── app/
│   ├── main.py
│   ├── store.py
│   ├── funnel.py
│   ├── heatmap.py
│   └── anomalies.py
│
├── pipeline/
│   ├── emit.py
│   ├── entry_exit_events.py
│   ├── zone_events.py
│   ├── billing_events.py
│   ├── event_generator.py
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

# Installation

## Clone Repository

```bash
git clone <repository-url>
cd store-inteligence
```

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Environment

Windows:

```bash
venv\Scripts\activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running Event Generation

Generate all retail events:

```bash
python pipeline/event_generator.py
```

This runs:

1. Entry pipeline
2. Zone pipeline
3. Billing pipeline

Generated events are written to:

```text
data/events/events.jsonl
```

---

# Loading Events into the API

```bash
python pipeline/load_events.py
```

---

# Running the API

```bash
uvicorn app.main:app --reload
```

API:

```text
http://localhost:8000
```

Swagger UI:

```text
http://localhost:8000/docs
```

---

# Docker Deployment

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

# Testing

Run all tests:

```bash
pytest -v
```

Tests cover:

* Health endpoint validation
* Metrics endpoint validation
* Funnel analytics
* Heatmap generation
* Anomaly detection
* Idempotent ingestion
* Staff exclusion logic
* Unknown store handling

---

# Design Decisions

Detailed architecture and engineering decisions are documented in:

* DESIGN.md
* CHOICES.md

These documents explain:

* Model selection
* Event schema design
* API architecture
* Tracking strategy
* AI-assisted engineering decisions
* Trade-offs and future improvements

---

# Limitations

* Re-entry detection is approximated using ByteTrack tracker continuity and visitor state transitions.
* Automated staff identification is not implemented; staff exclusion is supported through the event schema and analytics layer.
* Event storage is currently JSONL-based and in-memory for simplicity.
* Multi-camera identity re-identification is not implemented.

---

# Future Enhancements

* Staff identification models
* Multi-camera re-identification
* Real-time streaming analytics
* Queue depth estimation
* Customer journey reconstruction
* Distributed event storage
* Interactive analytics dashboard

---

# Submission Highlights

* End-to-end retail video analytics pipeline
* YOLOv8 + ByteTrack based visitor tracking
* Structured event generation
* Entry, zone, and billing analytics
* Funnel and heatmap analytics
* FastAPI intelligence layer
* Dockerized deployment
* Automated testing
* Comprehensive engineering documentation

Built for the Store Intelligence Engineering Challenge.
