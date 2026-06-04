from ultralytics import YOLO
import supervision as sv
import cv2

from emit import emit_event

VIDEO_PATH = r"data\videos\Store 2\Store 2\billing_area.mp4"

STORE_ID = "STORE_BRIGADE_001"
CAMERA_ID = "BILLING_CAM_01"

# Billing counter zone
ZONE_X1 = 250
ZONE_Y1 = 250

ZONE_X2 = 700
ZONE_Y2 = 850

# Faster model
model = YOLO("yolov8s.pt")

tracker = sv.ByteTrack()

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Failed to open video")
    exit()

track_state = {}

frame_count = 0

print("Processing billing events...\n")


def inside_billing_zone(cx, cy):

    return (
        ZONE_X1 <= cx <= ZONE_X2
        and
        ZONE_Y1 <= cy <= ZONE_Y2
    )


while True:

    success, frame = cap.read()

    if not success:
        break

    frame_count += 1

    # Process every 5th frame
    if frame_count % 5 != 0:
        continue

    if frame_count % 100 == 0:
        print(
            f"Processed {frame_count} frames"
        )

    results = model(
        frame,
        imgsz=960,
        conf=0.10,
        verbose=False
    )[0]

    detections = sv.Detections.from_ultralytics(
        results
    )

    detections = detections[
        detections.class_id == 0
    ]

    detections = tracker.update_with_detections(
        detections
    )

    if detections.tracker_id is None:
        continue

    current_time_ms = (
        cap.get(
            cv2.CAP_PROP_POS_MSEC
        )
    )

    for i in range(len(detections)):

        track_id = int(
            detections.tracker_id[i]
        )

        visitor_id = f"VIS_{track_id}"

        x1, y1, x2, y2 = (
            detections.xyxy[i]
        )

        confidence = float(
            detections.confidence[i]
        )

        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        inside = inside_billing_zone(
            cx,
            cy
        )

        if track_id not in track_state:

            track_state[track_id] = {
                "inside": inside,
                "enter_time": None,
                "last_dwell_emit": 0
            }

            if inside:

                emit_event(
                    visitor_id=visitor_id,
                    event_type="BILLING_QUEUE_JOIN",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
                )

                track_state[track_id][
                    "enter_time"
                ] = current_time_ms

            continue

        state = track_state[track_id]

        # JOIN

        if (
            not state["inside"]
            and inside
        ):

            emit_event(
                visitor_id=visitor_id,
                event_type="BILLING_QUEUE_JOIN",
                camera_id=CAMERA_ID,
                store_id=STORE_ID,
                confidence=confidence
            )

            state["enter_time"] = (
                current_time_ms
            )

        # DWELL

        if (
            inside
            and state["enter_time"]
            is not None
        ):

            dwell_ms = (
                current_time_ms
                - state["enter_time"]
            )

            if (
                dwell_ms
                >= state["last_dwell_emit"]
                + 10000
            ):

                emit_event(
                    visitor_id=visitor_id,
                    event_type="BILLING_QUEUE_DWELL",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    dwell_ms=int(dwell_ms),
                    confidence=confidence
                )

                state[
                    "last_dwell_emit"
                ] = dwell_ms

        # EXIT / ABANDON

        if (
            state["inside"]
            and not inside
        ):

            dwell_ms = (
                current_time_ms
                - state["enter_time"]
            )

            if dwell_ms >= 10000:

                emit_event(
                    visitor_id=visitor_id,
                    event_type="BILLING_QUEUE_EXIT",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
                )

            else:

                emit_event(
                    visitor_id=visitor_id,
                    event_type="BILLING_QUEUE_ABANDON",
                    camera_id=CAMERA_ID,
                    store_id=STORE_ID,
                    confidence=confidence
                )

        state["inside"] = inside

cap.release()

print("\nBilling processing complete.")

print(
    f"Processed {frame_count} frames total"
)