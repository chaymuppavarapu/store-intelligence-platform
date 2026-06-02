# CHOICES.md

# Engineering Decisions and Trade-offs

This document explains the major technical decisions made during the development of the Store Intelligence Platform.

The objective was to build an end-to-end system that converts CCTV footage into actionable retail analytics while remaining simple, explainable, and deployable within the challenge timeframe.

---

# Decision 1: Detection Model Selection

## Options Considered

### YOLOv8

Advantages:

* Fast inference
* Easy setup
* Strong community support
* Good retail surveillance performance
* Excellent documentation

Disadvantages:

* Not state-of-the-art accuracy
* Can miss heavily occluded people

### RT-DETR

Advantages:

* Higher accuracy
* Transformer-based architecture

Disadvantages:

* Slower inference
* More complex deployment
* Higher resource requirements

### MediaPipe

Advantages:

* Lightweight
* Easy installation

Disadvantages:

* Primarily optimized for pose estimation
* Less suitable for crowded retail scenes

---

## AI Recommendation

AI-assisted exploration suggested YOLOv8 and RT-DETR as the strongest candidates.

YOLOv8 was repeatedly recommended because the challenge prioritizes end-to-end delivery rather than maximizing benchmark accuracy.

---

## Final Choice

YOLOv8 Nano (yolov8n)

Reasoning:

The challenge rewards a complete pipeline more than marginal improvements in detection accuracy. YOLOv8 provided the fastest path to a working solution while maintaining acceptable detection quality.

---

# Decision 2: Tracking Strategy

## Options Considered

### ByteTrack

Advantages:

* Simple integration
* Strong real-time performance
* Good handling of short occlusions

### DeepSORT

Advantages:

* Appearance embeddings
* Better identity retention

Disadvantages:

* Additional complexity
* Extra model dependencies

### StrongSORT

Advantages:

* Improved identity consistency

Disadvantages:

* Heavier computational cost

---

## AI Recommendation

AI tools suggested both ByteTrack and DeepSORT.

DeepSORT was identified as more accurate for long-term identity preservation.

ByteTrack was recommended for faster implementation and easier integration.

---

## Final Choice

ByteTrack

Reasoning:

The project's immediate requirement was reliable visitor counting and movement tracking rather than long-duration identity persistence. ByteTrack achieved this with significantly lower implementation effort.

---

# Decision 3: Event Schema Design

## Options Considered

### Minimal Schema

Fields:

* timestamp
* event_type
* visitor_id

Advantages:

* Simple
* Easy storage

Disadvantages:

* Insufficient for analytics

### Extended Schema

Fields:

* visitor_id
* event_type
* confidence
* zone_id
* metadata
* dwell_ms
* staff flags

Advantages:

* Supports future analytics
* Compatible with challenge requirements

Disadvantages:

* Larger payload size

---

## AI Recommendation

AI-assisted design suggested retaining all challenge-required fields, even if some values are initially populated with placeholders.

---

## Final Choice

Extended Event Schema

Reasoning:

This minimizes future migration work and supports metrics, funnels, heatmaps, and anomaly detection without schema redesign.

---

# Decision 4: Event Storage

## Options Considered

### Relational Database

Advantages:

* Persistent
* Queryable

Disadvantages:

* Additional setup complexity

### JSONL Files

Advantages:

* Human-readable
* Easy debugging
* Append-only workflow
* Lightweight

Disadvantages:

* Not suitable for large-scale production workloads

---

## AI Recommendation

AI suggested JSONL for rapid prototyping and challenge delivery.

---

## Final Choice

JSONL Event Storage

Reasoning:

The challenge emphasizes demonstrating a working pipeline. JSONL provided the simplest and most transparent event storage mechanism.

---

# Decision 5: API Architecture

## Options Considered

### Microservices

Separate services for:

* Detection
* Event ingestion
* Analytics

Advantages:

* Scalable

Disadvantages:

* Operational complexity

### Single FastAPI Service

Advantages:

* Simpler deployment
* Faster development
* Easier debugging

Disadvantages:

* Less scalable

---

## AI Recommendation

AI suggested using a monolithic FastAPI service because the challenge scope is limited and evaluation focuses on correctness rather than large-scale deployment.

---

## Final Choice

Single FastAPI Service

Reasoning:

A monolithic architecture reduced complexity and accelerated development while fully satisfying challenge requirements.

---

# AI-Assisted Decisions

AI tools were used throughout development for:

* Architecture brainstorming
* Event schema validation
* API design suggestions
* Debugging support
* Dockerization guidance

However, all recommendations were reviewed manually.

Examples of decisions where AI suggestions were overridden:

1. Re-identification models were deferred because the project required a working end-to-end pipeline before optimization.
2. Database integration was postponed in favor of JSONL storage to accelerate delivery.
3. A simple line-crossing approach was chosen before implementing advanced trajectory analysis.

The final architecture reflects a balance between AI-generated recommendations and practical engineering constraints.
