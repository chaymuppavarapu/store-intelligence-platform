# CHOICES.md

# Engineering Decisions and Trade-Offs

This document describes the major engineering decisions made while building the Store Intelligence Platform, the alternatives considered, and the trade-offs accepted during implementation.

---

# 1. Person Detection Model Selection

## Selected

YOLOv8

## Alternatives Considered

* Faster R-CNN
* SSD
* YOLOv5
* YOLOv7

## Why YOLOv8

YOLOv8 was selected because it provides:

* Strong person detection accuracy
* Fast inference speed
* Easy deployment and integration
* Mature Python ecosystem
* Good performance on CCTV-style footage

The challenge primarily requires reliable visitor detection rather than fine-grained object classification. YOLOv8 provides a strong balance between accuracy and operational simplicity.

## Trade-Off

Larger detection models may provide slightly better accuracy but increase inference latency and computational cost.

The selected approach prioritizes practical deployment while maintaining strong detection performance.

---

# 2. Tracking Algorithm Selection

## Selected

ByteTrack

## Alternatives Considered

* DeepSORT
* StrongSORT
* OC-SORT

## Why ByteTrack

ByteTrack was selected because:

* It integrates easily with YOLO detections.
* It performs well in crowded environments.
* It maintains stable track identities.
* It requires minimal additional configuration.
* It provides strong real-time performance.

Maintaining visitor identities across frames is essential for generating ENTRY, EXIT, REENTRY, and dwell-time events.

## Trade-Off

ByteTrack is a multi-object tracker rather than a person re-identification system.

As a result:

* Re-entry detection is approximate.
* Cross-camera identity matching is not supported.
* Long-term identity persistence is limited.

A production implementation could incorporate appearance embeddings and person re-identification models.

---

# 3. Event-Driven Architecture

## Selected

Structured Event Generation

Instead of storing raw detections and tracks, the system converts visitor behavior into business-level events.

Generated events include:

```text
ENTRY
EXIT
REENTRY

ZONE_ENTER
ZONE_DWELL
ZONE_EXIT

BILLING_QUEUE_JOIN
BILLING_QUEUE_DWELL
BILLING_QUEUE_EXIT
BILLING_QUEUE_ABANDON
```

## Why

Retail operators care about customer behavior rather than bounding boxes.

Event generation provides:

* Cleaner analytics
* Easier downstream processing
* Better integration with business systems
* Reduced storage complexity

## Trade-Off

Some low-level tracking information is discarded in favor of higher-level business signals.

---

# 4. Event Storage Format

## Selected

JSONL (JSON Lines)

## Alternatives Considered

* CSV
* SQLite
* PostgreSQL
* Parquet

## Why JSONL

JSONL was selected because:

* Each event is independent.
* Events can be appended efficiently.
* Files are human-readable.
* Validation is simple.
* The format maps naturally to event streams.

Example:

```json
{"event_type":"ENTRY"}
{"event_type":"ZONE_ENTER"}
{"event_type":"BILLING_QUEUE_JOIN"}
```

## Trade-Off

JSONL is not optimized for large-scale analytics or querying.

Future implementations could use PostgreSQL, Kafka, or cloud-native event storage systems.

---

# 5. API Framework Selection

## Selected

FastAPI

## Alternatives Considered

* Flask
* Django REST Framework

## Why FastAPI

FastAPI was selected because:

* High performance
* Automatic OpenAPI documentation
* Strong typing through Pydantic
* Simple endpoint development
* Modern Python ecosystem

The framework enabled rapid development of analytics APIs while maintaining clean schema validation.

## Trade-Off

Large-scale production deployments would require additional infrastructure such as load balancing, caching, and API gateways.

---

# 6. Analytics Design

## Selected

On-Demand Analytics Computation

Analytics are computed directly from the ingested event stream.

Supported analytics include:

* Store Metrics
* Funnel Analytics
* Zone Heatmaps
* Anomaly Detection

## Why

This approach:

* Keeps implementation simple.
* Reduces preprocessing requirements.
* Enables rapid iteration.
* Keeps event storage and analytics loosely coupled.

## Trade-Off

Repeated calculations become more expensive as event volume grows.

Future versions could introduce pre-aggregated analytics tables and batch processing.

---

# 7. Funnel Design

## Selected Funnel

```text
ENTRY / REENTRY
        ↓
ZONE_VISIT
        ↓
BILLING
```

## Why

This represents a simplified retail customer journey.

The funnel provides visibility into:

* Store traffic
* Product engagement
* Checkout participation

## Trade-Off

Real customer journeys are more complex and may involve:

* Multiple product zones
* Repeat visits
* Non-linear shopping behavior

The MVP focuses on a simplified but interpretable funnel.

---

# 8. Zone-Based Analytics

## Selected

Fixed Zone Boundaries

Zones are defined using manually configured rectangular coordinates.

## Why

This approach is:

* Easy to implement
* Easy to understand
* Computationally efficient
* Suitable for MVP development

## Trade-Off

Manual zone configuration is required.

Future versions could support:

* Dynamic zone configuration
* Polygon-based zones
* Store-layout ingestion

---

# 9. Staff Exclusion Strategy

## Selected

Schema-Level Staff Support

The event schema supports:

```json
{
  "is_staff": true
}
```

Analytics endpoints automatically exclude staff-marked events from customer metrics.

## Why

This allows future integration of staff-identification systems without requiring changes to analytics logic.

## Current Limitation

Automated staff identification is not implemented in the MVP.

All generated events are currently treated as customer events.

Future versions could incorporate:

* Uniform detection
* Staff badge recognition
* Re-identification models

---

# 10. Re-Entry Handling

## Selected

Tracker-Based Re-Entry Detection

The system emits:

```text
REENTRY
```

when a previously exited tracked visitor crosses the entry line again.

## Why

The challenge explicitly evaluates re-entry handling.

Using existing tracker information provides a lightweight implementation without requiring additional identity models.

## Trade-Off

ByteTrack does not perform true person re-identification.

Re-entry detection should therefore be considered heuristic rather than identity-guaranteed.

---

# 11. Confidence Calibration

## Selected

Detector Confidence Propagation

The confidence score produced by YOLOv8 is propagated into every emitted event.

Example:

```json
{
  "event_type": "ENTRY",
  "confidence": 0.84
}
```

## Why

The challenge evaluates confidence calibration and event quality.

Instead of assigning a fixed confidence score, the platform preserves the detector confidence generated by YOLOv8.

This allows downstream systems to:

* Filter low-confidence events
* Audit event quality
* Build confidence-aware analytics

## Trade-Off

Detector confidence reflects detection certainty rather than business-event certainty.

Future implementations could combine:

* Detection confidence
* Tracking stability
* Event-specific heuristics

into a unified event confidence score.

---

# 12. Multiple Entry Videos

The dataset included multiple entrance videos.

For the MVP implementation, a single entrance stream was selected for entry-event generation to focus on accurate event extraction and analytics.

## Trade-Off

The architecture supports extending the pipeline to multiple entrance streams, but cross-camera identity matching was considered out of scope for the challenge timeframe.

---

# 13. Deployment Strategy

## Selected

Docker-Based Deployment

Components include:

* Dockerfile
* Docker Compose

## Why

Containerization improves:

* Reproducibility
* Portability
* Consistent environments
* Evaluation simplicity

Reviewers can run the platform with minimal setup effort.

---

# 14. AI-Assisted Development

AI tools were used as engineering assistants during development for:

* Architecture brainstorming
* Documentation drafting
* API design discussions
* Code review assistance
* Debugging support
* Test generation

All implementation decisions, event definitions, architecture choices, and validation steps were reviewed manually before inclusion in the final solution.

AI assistance accelerated development while maintaining human oversight and engineering judgment.

---

# 15. Future Improvements

Potential future enhancements include:

* Person re-identification
* Multi-camera tracking
* Automated staff detection
* Real-time streaming analytics
* Queue depth estimation
* Database-backed event storage
* Customer journey analytics
* Interactive dashboards
* Cloud-native deployment

---

# Conclusion

The Store Intelligence Platform prioritizes simplicity, explainability, rapid deployment, and extensibility.

The chosen architecture successfully transforms CCTV footage into structured behavioral events and actionable retail analytics while remaining flexible enough for future production-scale enhancements.
